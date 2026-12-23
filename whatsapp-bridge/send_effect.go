package main

import (
	"context"
	"errors"
	"fmt"
	"net/http"
	"time"

	"go.mau.fi/whatsmeow"
)

// What is known of a send that failed: nothing went out, or it may have. The MCP server passes
// the word on, and its client decides from it whether sending again could repeat the message.
const (
	effectNone    = "none"
	effectUnknown = "unknown"
)

// notSent is the answer of a send that stopped before the message was handed to WhatsApp.
func notSent(code, message string) SendMessageResponse {
	return SendMessageResponse{Message: message, Code: code, Effect: effectNone}
}

// sendErrorEffect classifies an error of whatsmeow's SendMessage. Only the errors it raises
// before it writes the message are "none". ErrNotConnected is not one of them: it is also what
// a retry returns after the first attempt went out and the socket dropped. Neither is
// ErrServerReturnedError, which may answer such a retry.
//
// The log gets the code and never the error, whose text can hold a number, a name or an upload
// URL with its token.
func sendErrorEffect(err error) (code, effect string) {
	switch {
	case errors.Is(err, whatsmeow.ErrNotLoggedIn):
		return "not_connected", effectNone
	case errors.Is(err, whatsmeow.ErrRecipientADJID), errors.Is(err, whatsmeow.ErrUnknownServer):
		return "invalid_recipient", effectNone
	case errors.Is(err, whatsmeow.ErrRecipientNotOnWhatsApp):
		return "not_on_whatsapp", effectNone
	case errors.Is(err, whatsmeow.ErrMessageTimedOut), errors.Is(err, context.DeadlineExceeded):
		return "timed_out", effectUnknown
	case errors.Is(err, whatsmeow.ErrServerReturnedError):
		return "server_error", effectUnknown
	case errors.Is(err, whatsmeow.ErrNotConnected), errors.As(err, new(*whatsmeow.DisconnectedError)):
		return "disconnected", effectUnknown
	}
	return "unconfirmed", effectUnknown
}

// sendWriteTimeout is how long a send may take to answer. It is a chosen ceiling, not a sum:
// whatsmeow waits up to 75 s for each of its questions to the server, an upload takes what the
// line allows, and a send first waits for the one before it.
const sendWriteTimeout = 300 * time.Second

// sendWorkTimeout is when a send that is still going stops, so that nothing is handed to WhatsApp
// after the caller was told that the outcome is unknown. The last 10 s are for the answer. A
// variable so that tests can shorten it.
var sendWorkTimeout = sendWriteTimeout - 10*time.Second

// The calls of a send that reach WhatsApp. Variables so that tests can stand in for it.
var (
	clientConnected = (*whatsmeow.Client).IsConnected
	lookUpUser      = (*whatsmeow.Client).GetUserInfo
	uploadMedia     = (*whatsmeow.Client).Upload
	sendToWhatsApp  = (*whatsmeow.Client).SendMessage
)

// allowLongSend replaces the server's 60 s write timeout for one request. Past it the connection
// closes without an answer, and the caller cannot know that the message went out.
func allowLongSend(w http.ResponseWriter) {
	if err := http.NewResponseController(w).SetWriteDeadline(time.Now().Add(sendWriteTimeout)); err != nil {
		fmt.Printf("Warning: a send keeps the server's write timeout: %v\n", err)
	}
}

// sendContext bounds the work of one send. It does not come from the request: a caller that
// hangs up must not stop a send halfway.
func sendContext() (context.Context, context.CancelFunc) {
	return context.WithTimeout(context.Background(), sendWorkTimeout)
}
