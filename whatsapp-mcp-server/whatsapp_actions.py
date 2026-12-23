"""Tenant-routed WhatsApp bridge actions and media helpers."""

import base64
import json
import os
from typing import Any

import requests

import audio
from tenant_context import TENANT_ID_HEADER, current_identity
from tool_errors import SendError, never_connected

WHATSAPP_API_BASE_URL = os.getenv("WHATSAPP_API_URL", "http://localhost:8081/api")

# Above the tenant gateway's own 65 s (tenant_gateway.py), so the gateway's answer
# arrives first; the bridge itself gives a media download 60 s to write.
DOWNLOAD_TIMEOUT_SECONDS = 70

# The same ladder for a send, a step above the gateway's 305 s and the bridge's 300 s, which
# is a chosen ceiling. The bridge answers only when WhatsApp has the message, and each of
# whatsmeow's questions to the server may alone take 75 s: at the 60 s and 65 s these two had,
# a message that did go out was called unconfirmed. The bridge stops its own work at 290 s
# and hands nothing to WhatsApp after that.
SEND_TIMEOUT_SECONDS = 310

# The statuses the bridge and the gateway answer before they try to send anything.
_REFUSED_STATUSES = frozenset({400, 401, 403, 404, 405})

_UNCONFIRMED = (
    "WhatsApp did not confirm this send, so it may have gone out. Do not send it again before checking the chat."
)
# By the code the bridge gives a send it did not make. Its own text names the recipient.
_NOT_SENT = {
    "refused": "Nothing was sent: the WhatsApp bridge refused the request. Check the recipient and the ids.",
    "bridge_unavailable": "Nothing was sent: the WhatsApp bridge is not reachable.",
    "not_connected": "Nothing was sent: WhatsApp is not connected.",
    "invalid_recipient": "Nothing was sent: the recipient is not a phone number or a JID that WhatsApp accepts.",
    "not_on_whatsapp": "Nothing was sent: the recipient is not on WhatsApp.",
    "media_rejected": "Nothing was sent: the file is outside the folders in WHATSAPP_MEDIA_ROOTS, or unreadable.",
    "media_not_uploaded": "Nothing was sent: the file could not be uploaded to WhatsApp.",
    "not_sent": "Nothing was sent: the WhatsApp bridge could not prepare the message.",
    "invalid_audio": "Nothing was sent: the file is not valid Ogg Opus audio.",
}


def _read_bridge_token() -> str:
    token = os.getenv("WHATSAPP_BRIDGE_TOKEN", "").strip()
    if len(token) < 16:
        raise RuntimeError("WHATSAPP_BRIDGE_TOKEN is required and must be at least 16 characters")
    return token


def _bridge_headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {_read_bridge_token()}",
        TENANT_ID_HEADER: current_identity(),
    }


def _refuse(message: str) -> SendError:
    return SendError("invalid_arguments", message, "none")


def _post_send(path: str, payload: dict[str, Any], sent_key: str) -> dict[str, Any]:
    """Ask the bridge to send, and return its answer once it says `sent_key` is true.

    Raises:
        SendError: With effect `none` only when the bridge never got the request, refused it,
            or says that it sent nothing. A bridge that took the request and gave no clear
            answer may have sent it.
    """
    try:
        headers = _bridge_headers()
    except RuntimeError as exc:
        raise SendError("not_configured", f"Nothing was sent: {exc}.", "none") from None
    try:
        response = requests.post(
            f"{WHATSAPP_API_BASE_URL}{path}", json=payload, headers=headers, timeout=SEND_TIMEOUT_SECONDS
        )
    except requests.RequestException as exc:
        if never_connected(exc):
            raise SendError("bridge_unavailable", _NOT_SENT["bridge_unavailable"], "none") from None
        raise SendError("unconfirmed", _UNCONFIRMED, "unknown") from None

    try:
        answer = response.json()
    except ValueError:
        answer = None
    if not isinstance(answer, dict):
        answer = {}
    if response.status_code == 200 and answer.get(sent_key) is True:
        return answer
    if response.status_code in _REFUSED_STATUSES or answer.get("effect") == "none":
        code = answer.get("code")
        if not isinstance(code, str) or code not in _NOT_SENT:
            code = "refused"
        raise SendError(code, _NOT_SENT[code], "none")
    raise SendError("unconfirmed", _UNCONFIRMED, "unknown")


def _check_file(recipient: str, media_path: str) -> None:
    if not recipient.strip():
        raise _refuse("Recipient must be provided")
    if not media_path:
        raise _refuse("Media path must be provided")
    if not os.path.isfile(media_path):
        raise _refuse("Media file not found")


def send_message(
    recipient: str,
    message: str,
    quoted_message_id: str = "",
    quoted_sender_jid: str = "",
    quoted_content: str = "",
) -> str:
    """Send a text and return the bridge's status message; SendError when it failed."""
    if not recipient.strip():
        raise _refuse("Recipient must be provided")
    if not message:
        raise _refuse("Message must be provided")

    payload: dict[str, Any] = {
        "recipient": recipient,
        "message": message,
    }
    if quoted_message_id:
        payload["quoted_message_id"] = quoted_message_id
        payload["quoted_sender_jid"] = quoted_sender_jid
        payload["quoted_content"] = quoted_content
    return _post_send("/send", payload, "success").get("message", "Message sent")


def send_file(recipient: str, media_path: str) -> str:
    """Send a file and return the bridge's status message; SendError when it failed."""
    _check_file(recipient, media_path)
    payload = {"recipient": recipient, "media_path": media_path}
    return _post_send("/send", payload, "success").get("message", "Message sent")


def send_audio_message(recipient: str, media_path: str) -> str:
    """Send audio as a voice message, converted to Opus when it is not .ogg; SendError when it failed."""
    _check_file(recipient, media_path)
    if not media_path.endswith(".ogg"):
        try:
            media_path = audio.convert_to_opus_ogg_temp(media_path)
        except Exception:
            raise SendError(
                "audio_not_converted",
                "Nothing was sent: the audio could not be converted to Opus. ffmpeg may be missing; "
                "send_file sends the file as it is.",
                "none",
            ) from None
    payload = {"recipient": recipient, "media_path": media_path}
    return _post_send("/send", payload, "success").get("message", "Message sent")


def send_reaction(
    recipient: str,
    message_id: str,
    emoji: str,
    from_me: bool = False,
    sender_jid: str = "",
) -> str:
    """Send (or remove) a reaction to a WhatsApp message.

    Args:
        recipient: The chat JID the message belongs to (phone JID or group JID).
        message_id: The ID of the message to react to.
        emoji: The reaction emoji. Pass an empty string to remove an existing reaction.
        from_me: Whether the original message was sent by the current user.
        sender_jid: JID of the original message sender (required for group messages
                    when from_me is False so the bridge can build the correct key).

    Returns:
        The status message; SendError when the reaction failed.
    """
    if not recipient.strip():
        raise _refuse("Recipient must be provided")
    if not message_id:
        raise _refuse("Message ID must be provided")
    if recipient.endswith("@g.us") and not from_me and not sender_jid:
        raise _refuse("sender_jid is required for group reactions when from_me is false")

    payload: dict[str, Any] = {
        "recipient": recipient,
        "message_id": message_id,
        "emoji": emoji,
        "from_me": from_me,
        "sender_jid": sender_jid,
    }
    _post_send("/react", payload, "ok")
    return "Reaction sent"


def download_media(message_id: str, chat_jid: str) -> str | None:
    """Download media from a message and return the local file path.

    Args:
        message_id: The ID of the message containing the media
        chat_jid: The JID of the chat containing the message

    Returns:
        The local file path if download was successful, None otherwise
    """
    try:
        url = f"{WHATSAPP_API_BASE_URL}/download"
        payload = {"message_id": message_id, "chat_jid": chat_jid}

        response = requests.post(url, json=payload, headers=_bridge_headers(), timeout=DOWNLOAD_TIMEOUT_SECONDS)

        if response.status_code == 200:
            result = response.json()
            if result.get("success", False):
                path = result.get("path")
                print(f"Media downloaded successfully: {path}")
                return path
            else:
                print(f"Download failed: {result.get('message', 'Unknown error')}")
                return None
        else:
            print(f"Error: HTTP {response.status_code} - {response.text}")
            return None

    except requests.RequestException as e:
        print(f"Request error: {str(e)}")
        return None
    except json.JSONDecodeError:
        print(f"Error parsing response: {response.text}")
        return None
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return None


# The media a browser can actually paint. Everything else stays a chip in the view:
# a rendered panel has nothing to do with an opus blob, and inlining one would only
# spend bytes on something no <img> will ever show.
INLINE_MEDIA_MIME = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
}

# WhatsApp compresses what it sends before it ever reaches the store: measured
# 2026-08-23 over a real store, 28 files, median 200 KB and the largest 568 KB. So
# 800 KB admits every ordinary photo while still refusing to hand a browser
# something unbounded -- base64 inflates by a third, and a view is a panel, not a
# file viewer. A file over the cap keeps its chip and reports its size.
MAX_INLINE_MEDIA_BYTES = 800_000


def media_data_url(message_id: str, chat_jid: str) -> dict[str, Any]:
    """Download a message's media and return it as a `data:` URL.

    `download_media` returns a path inside the container, which is exactly no use
    to a rendered view: the browser cannot open it and the sandboxed frame may not
    fetch anything. The bytes have to travel in the tool result, so this is the
    same download followed by a read.

    Returns:
        On success `{"success": True, "mime": ..., "bytes": ..., "data_url": ...}`.
        On refusal `success` is False and `reason` names which of the three ways it
        failed -- the download, the type, or the cap -- because "no image" with no
        reason is the kind of blank a view cannot explain to anyone.
    """
    path = download_media(message_id, chat_jid)
    if not path:
        return {"success": False, "reason": "unavailable", "message": "The media could not be downloaded."}

    mime = INLINE_MEDIA_MIME.get(os.path.splitext(path)[1].lower())
    if mime is None:
        return {
            "success": False,
            "reason": "not_inlinable",
            "message": f"{os.path.splitext(path)[1] or 'this file'} is not an image a view can paint.",
        }

    try:
        size = os.path.getsize(path)
        if size > MAX_INLINE_MEDIA_BYTES:
            return {
                "success": False,
                "reason": "too_large",
                "bytes": size,
                "message": f"{size} bytes is over the {MAX_INLINE_MEDIA_BYTES}-byte inline cap.",
            }
        with open(path, "rb") as handle:
            blob = handle.read()
    except OSError as err:
        return {"success": False, "reason": "unreadable", "message": str(err)}

    return {
        "success": True,
        "mime": mime,
        "bytes": len(blob),
        "data_url": "data:" + mime + ";base64," + base64.b64encode(blob).decode("ascii"),
    }
