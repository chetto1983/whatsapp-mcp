package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"net/url"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"go.mau.fi/whatsmeow"
	waProto "go.mau.fi/whatsmeow/binary/proto"
	"go.mau.fi/whatsmeow/socket"
	"go.mau.fi/whatsmeow/types"
)

const effectTestToken = "supersecrettoken1234567890abcdef"

// deadlineRecorder is a response recorder that also takes the write deadline a handler asks for.
type deadlineRecorder struct {
	*httptest.ResponseRecorder
	deadline time.Time
}

func (r *deadlineRecorder) SetWriteDeadline(deadline time.Time) error {
	r.deadline = deadline
	return nil
}

func postToBridge(t *testing.T, path, body string, mediaRoots []string) (*deadlineRecorder, map[string]any) {
	t.Helper()
	handler := newRESTMux(newTestClient(&mockLIDStore{}), newTestMessageStore(t), 8080, effectTestToken, mediaRoots, &pairingState{})
	req := httptest.NewRequest(http.MethodPost, "http://127.0.0.1:8080"+path, strings.NewReader(body))
	req.Header.Set("Authorization", "Bearer "+effectTestToken)
	resp := &deadlineRecorder{ResponseRecorder: httptest.NewRecorder()}
	handler.ServeHTTP(resp, req)
	var answer map[string]any
	if err := json.Unmarshal(resp.Body.Bytes(), &answer); err != nil {
		t.Fatalf("answer is not JSON: %q", resp.Body.String())
	}
	return resp, answer
}

// Every failed send answered 500 with a sentence, so a caller could not tell a message that never
// left from one whose receipt was lost, and could only guess whether sending again would repeat it.
func TestSendsThatNeverLeftSaySo(t *testing.T) {
	root := t.TempDir()
	cases := []struct {
		name, path, body, code string
		status                 int
	}{
		{"message while disconnected", "/api/send", `{"recipient":"15551234567","message":"hi"}`, "not_connected", 500},
		{"file outside the roots", "/api/send", `{"recipient":"15551234567","media_path":"/etc/passwd"}`, "media_rejected", 403},
		{"reaction while disconnected", "/api/react", `{"recipient":"15551234567@s.whatsapp.net","message_id":"3EB0","emoji":"👍"}`, "not_connected", 500},
		{"own reaction while logged out", "/api/react", `{"recipient":"15551234567@s.whatsapp.net","message_id":"3EB0","emoji":"👍","from_me":true}`, "not_connected", 503},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			resp, answer := postToBridge(t, tc.path, tc.body, []string{root})
			if resp.Code != tc.status || answer["code"] != tc.code || answer["effect"] != effectNone {
				t.Fatalf("got %d %v, want %d with code %q and effect %q", resp.Code, answer, tc.status, tc.code, effectNone)
			}
		})
	}
}

func TestSendErrorEffect(t *testing.T) {
	cases := []struct {
		err          error
		code, effect string
	}{
		{whatsmeow.ErrNotLoggedIn, "not_connected", effectNone},
		{whatsmeow.ErrRecipientADJID, "invalid_recipient", effectNone},
		{fmt.Errorf("%w example.org", whatsmeow.ErrUnknownServer), "invalid_recipient", effectNone},
		{fmt.Errorf("%w: no LID found", whatsmeow.ErrRecipientNotOnWhatsApp), "not_on_whatsapp", effectNone},
		// The message was on the wire when each of these was raised, or may have been.
		{whatsmeow.ErrMessageTimedOut, "timed_out", effectUnknown},
		{context.DeadlineExceeded, "timed_out", effectUnknown},
		{whatsmeow.ErrNotConnected, "disconnected", effectUnknown},
		{&whatsmeow.DisconnectedError{Action: "message send"}, "disconnected", effectUnknown},
		{fmt.Errorf("%w 463", whatsmeow.ErrServerReturnedError), "server_error", effectUnknown},
		{errors.New("failed to send message node: broken pipe"), "unconfirmed", effectUnknown},
	}
	for _, tc := range cases {
		code, effect := sendErrorEffect(tc.err)
		if code != tc.code || effect != tc.effect {
			t.Errorf("sendErrorEffect(%v) = %q, %q; want %q, %q", tc.err, code, effect, tc.code, tc.effect)
		}
	}
}

// The server's own write timeout is 60 s, less than whatsmeow alone may wait for a receipt: past
// it the connection closed without an answer, on a message that had gone out.
func TestSendsMayAnswerPastTheServersWriteTimeout(t *testing.T) {
	for path, body := range map[string]string{
		"/api/send":  `{"recipient":"15551234567","message":"hi"}`,
		"/api/react": `{"recipient":"15551234567@s.whatsapp.net","message_id":"3EB0","emoji":"👍"}`,
	} {
		resp, _ := postToBridge(t, path, body, nil)
		if left := time.Until(resp.deadline); left < sendWriteTimeout-10*time.Second || left > sendWriteTimeout {
			t.Errorf("%s may answer for %v, want about %v", path, left, sendWriteTimeout)
		}
	}

	server := httptest.NewUnstartedServer(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		allowLongSend(w)
		time.Sleep(200 * time.Millisecond)
		_, _ = io.WriteString(w, "sent")
	}))
	server.Config.WriteTimeout = 50 * time.Millisecond
	server.Start()
	defer server.Close()
	resp, err := http.Get(server.URL)
	if err != nil {
		t.Fatalf("the answer was cut by the server's write timeout: %v", err)
	}
	defer func() { _ = resp.Body.Close() }()
	if body, _ := io.ReadAll(resp.Body); string(body) != "sent" {
		t.Fatalf("got %q", body)
	}
}

type sendCall = func(*whatsmeow.Client, context.Context, types.JID, *waProto.Message, ...whatsmeow.SendRequestExtra) (whatsmeow.SendResponse, error)

func sendReturning(err error) sendCall {
	return func(*whatsmeow.Client, context.Context, types.JID, *waProto.Message, ...whatsmeow.SendRequestExtra) (whatsmeow.SendResponse, error) {
		return whatsmeow.SendResponse{ID: "3EB0"}, err
	}
}

// connectedBridge makes the bridge believe that it is connected, with a WhatsApp that accepts
// everything. The test may replace each call again; all are put back when it ends.
func connectedBridge(t *testing.T) {
	t.Helper()
	connected, lookUp, upload, send, limit := clientConnected, lookUpUser, uploadMedia, sendToWhatsApp, sendWorkTimeout
	t.Cleanup(func() {
		clientConnected, lookUpUser, uploadMedia, sendToWhatsApp, sendWorkTimeout = connected, lookUp, upload, send, limit
	})
	clientConnected = func(*whatsmeow.Client) bool { return true }
	lookUpUser = func(*whatsmeow.Client, context.Context, []types.JID) (map[types.JID]types.UserInfo, error) {
		return nil, nil
	}
	uploadMedia = func(*whatsmeow.Client, context.Context, []byte, whatsmeow.MediaType) (whatsmeow.UploadResponse, error) {
		return whatsmeow.UploadResponse{}, nil
	}
	sendToWhatsApp = sendReturning(nil)
}

func outboxFile(t *testing.T) (root, file string) {
	t.Helper()
	root, err := filepath.EvalSymlinks(t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	file = filepath.Join(root, "file.pdf")
	if err := os.WriteFile(file, []byte("x"), 0o600); err != nil {
		t.Fatal(err)
	}
	return root, file
}

const (
	messageBody  = `{"recipient":"15551234567","message":"the secret plan"}`
	reactionBody = `{"recipient":"15551234567@s.whatsapp.net","message_id":"3EB0","emoji":"👍"}`
)

func TestSendHandlersReportWhatSendMessageReturned(t *testing.T) {
	connectedBridge(t)
	cases := []struct {
		err    error
		status int
		code   any
		effect any
	}{
		{nil, http.StatusOK, nil, nil},
		{whatsmeow.ErrRecipientNotOnWhatsApp, http.StatusInternalServerError, "not_on_whatsapp", effectNone},
		{whatsmeow.ErrMessageTimedOut, http.StatusInternalServerError, "timed_out", effectUnknown},
	}
	for path, body := range map[string]string{"/api/send": messageBody, "/api/react": reactionBody} {
		for _, tc := range cases {
			sendToWhatsApp = sendReturning(tc.err)
			resp, answer := postToBridge(t, path, body, nil)
			if resp.Code != tc.status || answer["code"] != tc.code || answer["effect"] != tc.effect {
				t.Errorf("%s after %v: got %d %v, want %d, code %v, effect %v", path, tc.err, resp.Code, answer, tc.status, tc.code, tc.effect)
			}
		}
	}
}

// The person is told that the message may have gone out, checks the chat, does not find it and
// sends it again: one that leaves after that reaches the recipient twice.
func TestNothingLeavesAfterTheDeadline(t *testing.T) {
	const work = 100 * time.Millisecond
	left := make(chan string, 16)
	slow := func(ctx context.Context, what string) error {
		select {
		case <-ctx.Done():
			return ctx.Err()
		case <-time.After(5 * work):
			left <- what
			return nil
		}
	}
	root, file := outboxFile(t)
	fileBody := fmt.Sprintf(`{"recipient":"15551234567","media_path":%q}`, file)
	cases := []struct {
		name, path, body, code, effect string
	}{
		{"message", "/api/send", messageBody, "timed_out", effectUnknown},
		{"reaction", "/api/react", reactionBody, "timed_out", effectUnknown},
		{"upload", "/api/send", fileBody, "media_not_uploaded", effectNone},
		{"lookup", "/api/send", messageBody, "timed_out", effectUnknown},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			connectedBridge(t)
			sendWorkTimeout = work
			lookUpUser = func(_ *whatsmeow.Client, ctx context.Context, _ []types.JID) (map[types.JID]types.UserInfo, error) {
				if tc.name == "lookup" {
					return nil, slow(ctx, "lookup")
				}
				return nil, nil
			}
			uploadMedia = func(_ *whatsmeow.Client, ctx context.Context, _ []byte, _ whatsmeow.MediaType) (whatsmeow.UploadResponse, error) {
				return whatsmeow.UploadResponse{}, slow(ctx, "upload")
			}
			sendToWhatsApp = func(_ *whatsmeow.Client, ctx context.Context, _ types.JID, _ *waProto.Message, _ ...whatsmeow.SendRequestExtra) (whatsmeow.SendResponse, error) {
				return whatsmeow.SendResponse{}, slow(ctx, "send")
			}
			_, answer := postToBridge(t, tc.path, tc.body, []string{root})
			if answer["code"] != tc.code || answer["effect"] != tc.effect {
				t.Errorf("got %v, want code %q and effect %q", answer, tc.code, tc.effect)
			}
		})
	}
	time.Sleep(6 * work)
	select {
	case what := <-left:
		t.Fatalf("a %s went on past the deadline", what)
	default:
	}
}

// The deadline holds only because whatsmeow looks at the context before it writes a frame.
func TestWhatsmeowWritesNoFrameAfterTheDeadline(t *testing.T) {
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	if err := new(socket.NoiseSocket).SendFrame(ctx, []byte("message")); !errors.Is(err, context.Canceled) {
		t.Fatalf("SendFrame = %v, want %v", err, context.Canceled)
	}
}

func TestSendWorkEndsBeforeItsAnswerIsDue(t *testing.T) {
	if sendWorkTimeout <= 0 || sendWorkTimeout >= sendWriteTimeout {
		t.Fatalf("the work may take %v, and its answer is cut at %v", sendWorkTimeout, sendWriteTimeout)
	}
}

func captureStdout(t *testing.T, run func()) string {
	t.Helper()
	readPipe, writePipe, err := os.Pipe()
	if err != nil {
		t.Fatal(err)
	}
	stdout := os.Stdout
	os.Stdout = writePipe
	defer func() { os.Stdout = stdout }()
	run()
	os.Stdout = stdout
	_ = writePipe.Close()
	logged, err := io.ReadAll(readPipe)
	if err != nil {
		t.Fatal(err)
	}
	return string(logged)
}

func TestSendLogCarriesACodeAndNothingPrivate(t *testing.T) {
	connectedBridge(t)
	root, file := outboxFile(t)
	private := &url.Error{
		Op:  "Post",
		URL: "https://mmg.whatsapp.net/mms/document/hash?auth=AUTH-SECRET&token=TOKEN-SECRET",
		Err: errors.New("no answer for Anna Rossi, 15551234567@s.whatsapp.net"),
	}
	logged := captureStdout(t, func() {
		lookUpUser = func(*whatsmeow.Client, context.Context, []types.JID) (map[types.JID]types.UserInfo, error) {
			return nil, private
		}
		for _, recipient := range []string{"15551234567", "Anna Rossi", "120363012345678901@g.us"} {
			postToBridge(t, "/api/send", fmt.Sprintf(`{"recipient":%q,"message":"the secret plan"}`, recipient), nil)
		}
		sendToWhatsApp = sendReturning(private)
		postToBridge(t, "/api/send", messageBody, nil)
		postToBridge(t, "/api/react", reactionBody, nil)
		uploadMedia = func(*whatsmeow.Client, context.Context, []byte, whatsmeow.MediaType) (whatsmeow.UploadResponse, error) {
			return whatsmeow.UploadResponse{}, private
		}
		postToBridge(t, "/api/send", fmt.Sprintf(`{"recipient":"Anna Rossi","media_path":%q}`, file), []string{root})
	})
	for _, line := range []string{
		`/api/send success=true`,
		`/api/send success=false code="unconfirmed"`,
		`/api/react success=false code="unconfirmed"`,
		`/api/send success=false code="media_not_uploaded"`,
	} {
		if !strings.Contains(logged, line) {
			t.Errorf("the log does not carry %q: %q", line, logged)
		}
	}
	for _, secret := range []string{"15551234567", "120363012345678901", "Anna", "Rossi", "secret plan", "SECRET", "https://"} {
		if strings.Contains(logged, secret) {
			t.Errorf("the log carries %q: %q", secret, logged)
		}
	}
}

func TestADeadlineThatCannotBeExtendedIsLogged(t *testing.T) {
	logged := captureStdout(t, func() { allowLongSend(httptest.NewRecorder()) })
	if !strings.Contains(logged, "Warning") || !strings.Contains(logged, http.ErrNotSupported.Error()) {
		t.Errorf("a refused deadline logged %q", logged)
	}
	logged = captureStdout(t, func() { allowLongSend(&deadlineRecorder{ResponseRecorder: httptest.NewRecorder()}) })
	if logged != "" {
		t.Errorf("a deadline that was extended logged %q", logged)
	}
}
