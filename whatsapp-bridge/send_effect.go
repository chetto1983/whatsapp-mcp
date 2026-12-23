package main

import (
	"errors"
	"net/http"
	"regexp"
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
func sendErrorEffect(err error) (code, effect string) {
	switch {
	case errors.Is(err, whatsmeow.ErrNotLoggedIn):
		return "not_connected", effectNone
	case errors.Is(err, whatsmeow.ErrRecipientADJID), errors.Is(err, whatsmeow.ErrUnknownServer):
		return "invalid_recipient", effectNone
	case errors.Is(err, whatsmeow.ErrRecipientNotOnWhatsApp):
		return "not_on_whatsapp", effectNone
	}
	return "unconfirmed", effectUnknown
}

// sendWriteTimeout is how long a send may take to answer: up to 75 s for whatsmeow to look the
// recipient up, 75 s to wait for the server's receipt, and the rest to upload a file.
const sendWriteTimeout = 300 * time.Second

// allowLongSend replaces the server's 60 s write timeout for one request. Past it the connection
// closes without an answer, and the caller cannot know that the message went out.
func allowLongSend(w http.ResponseWriter) {
	_ = http.NewResponseController(w).SetWriteDeadline(time.Now().Add(sendWriteTimeout))
}

var longNumber = regexp.MustCompile(`[0-9][0-9-]{5,}`)

// logSafe drops the phone numbers, LIDs and group ids from a text bound for the log, which must
// not say who was written to. whatsmeow puts them in its errors.
func logSafe(text string) string {
	return longNumber.ReplaceAllString(text, "…")
}
