package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"go.mau.fi/whatsmeow"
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
		{whatsmeow.ErrMessageTimedOut, "unconfirmed", effectUnknown},
		{whatsmeow.ErrNotConnected, "unconfirmed", effectUnknown},
		{&whatsmeow.DisconnectedError{Action: "message send"}, "unconfirmed", effectUnknown},
		{fmt.Errorf("%w 463", whatsmeow.ErrServerReturnedError), "unconfirmed", effectUnknown},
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

func TestSendLogNamesNeitherTheRecipientNorTheText(t *testing.T) {
	root, err := filepath.EvalSymlinks(t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	file := filepath.Join(root, "file.pdf")
	if err := os.WriteFile(file, []byte("x"), 0o600); err != nil {
		t.Fatal(err)
	}
	readPipe, writePipe, err := os.Pipe()
	if err != nil {
		t.Fatal(err)
	}
	stdout := os.Stdout
	os.Stdout = writePipe
	defer func() { os.Stdout = stdout }()
	for _, recipient := range []string{"15551234567", "15551234567@s.whatsapp.net", "120363012345678901@g.us"} {
		postToBridge(t, "/api/send", fmt.Sprintf(`{"recipient":%q,"message":"the secret plan"}`, recipient), nil)
		postToBridge(t, "/api/send", fmt.Sprintf(`{"recipient":%q,"message":"the secret plan","media_path":%q}`, recipient, file), []string{root})
	}
	os.Stdout = stdout
	_ = writePipe.Close()
	logged, err := io.ReadAll(readPipe)
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(string(logged), `code="not_connected"`) {
		t.Fatalf("the log does not say why the send failed: %q", logged)
	}
	for _, private := range []string{"15551234567", "120363012345678901", "secret plan"} {
		if strings.Contains(string(logged), private) {
			t.Errorf("the log carries %q: %q", private, logged)
		}
	}
}

func TestLogSafeHidesWhoAnErrorNames(t *testing.T) {
	got := logSafe("failed to get user info for 15551234567@s.whatsapp.net in 393331234567-1600000000@g.us: server returned error 463")
	want := "failed to get user info for …@s.whatsapp.net in …@g.us: server returned error 463"
	if got != want {
		t.Fatalf("logSafe = %q, want %q", got, want)
	}
}
