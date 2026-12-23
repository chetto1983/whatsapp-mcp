"""The WhatsApp MCP server.

Fifteen tools over the bridge's SQLite store and REST API. Two of them —
`list_messages` and `list_chats` — are additionally bound to MCP Apps views
(`apps_ui`), so a host that negotiated `io.modelcontextprotocol/ui` renders a
transcript or a chat index instead of a wall of JSON. Every host receives the
same tool payload either way.
`download_media` also links a `whatsapp-media://` resource (`media_files`) that a
client reads the file's bytes back through, on the same authenticated session.

Env-var handling is deferred to the `__main__` block so importing this module
never parses env vars or exits the process.
"""

import os
import signal
import sys
from typing import Any

from mcp_types import CallToolResult, ToolAnnotations

import media_files
from apps_ui import CLIENT_URI, build_apps, openai_alias
from mcp_config import resolve_run_kwargs, resolve_transport
from mcp_security import JWTTokenVerifier, OAuthConfig, auth_settings
from tenant_context import SubjectTenantMiddleware
from tool_errors import WhatsAppServer
from whatsapp import (
    get_chat as whatsapp_get_chat,
)
from whatsapp import (
    get_contact_chats as whatsapp_get_contact_chats,
)
from whatsapp import (
    get_direct_chat_by_contact as whatsapp_get_direct_chat_by_contact,
)
from whatsapp import (
    get_last_interaction as whatsapp_get_last_interaction,
)
from whatsapp import (
    get_message_context as whatsapp_get_message_context,
)
from whatsapp import (
    get_sender_name as whatsapp_get_sender_name,
)
from whatsapp import (
    list_chats as whatsapp_list_chats,
)
from whatsapp import (
    list_messages as whatsapp_list_messages,
)
from whatsapp import (
    media_data_url as whatsapp_media_data_url,
)
from whatsapp import (
    msg_to_dict,
)
from whatsapp import (
    search_contacts as whatsapp_search_contacts,
)
from whatsapp import (
    send_audio_message as whatsapp_audio_voice_message,
)
from whatsapp import (
    send_file as whatsapp_send_file,
)
from whatsapp import (
    send_message as whatsapp_send_message,
)
from whatsapp import (
    send_reaction as whatsapp_send_reaction,
)

# The view-bound tools are registered on the extension, and MCPServer consumes
# the extension at construction — so they are declared BEFORE the server exists,
# and the remaining tools after it. That ordering is a constraint of the
# extension framework (SEP-2133), not a style choice.
apps = build_apps()

# What each tool does, for a client that decides from this whether to ask first. Reads and
# downloads stay inside the account's own chats; a send reaches someone and cannot be undone.
READS = ToolAnnotations(read_only_hint=True, open_world_hint=False)
SAVES = ToolAnnotations(destructive_hint=False, idempotent_hint=True, open_world_hint=False)
SENDS = ToolAnnotations(destructive_hint=True, open_world_hint=True)


def sends(*message_fields: str) -> dict[str, Any]:
    """The `_meta` of a tool that sends: the arguments that name who gets it, and those that are its text.

    A client may let the person correct the text before it goes; an empty list says that this
    send has none.
    """
    return {"recipient_fields": ["recipient"], "message_fields": list(message_fields)}


@apps.tool(resource_uri=CLIENT_URI, meta=openai_alias(CLIENT_URI), title="Read WhatsApp messages", annotations=READS)
def list_messages(
    after: str | None = None,
    before: str | None = None,
    sender_phone_number: str | None = None,
    chat_jid: str | None = None,
    query: str | None = None,
    limit: int = 50,
    page: int = 0,
    include_context: bool = True,
    context_before: int = 1,
    context_after: int = 1,
    sort_by: str = "newest",
) -> list[dict[str, Any]]:
    """Get WhatsApp messages matching specified criteria with optional context.

    Each message includes sender_display showing "Name (phone)" for easy identification.

    Args:
        after: ISO-8601 date string (e.g., "2026-01-01" or "2026-01-01T09:00:00")
        before: ISO-8601 date string (e.g., "2026-01-09" or "2026-01-09T18:00:00")
        sender_phone_number: Phone number to filter by sender (e.g., "12025551234")
        chat_jid: Chat JID to filter by (e.g., "12025551234@s.whatsapp.net" or group JID)
        query: Search term to filter messages by content
        limit: Max messages to return (default 50, max 500)
        page: Page number for pagination (default 0)
        include_context: Include surrounding messages for context (default True)
        context_before: Messages to include before each match (default 1)
        context_after: Messages to include after each match (default 1)
        sort_by: "newest" (default, most recent first) or "oldest" (chronological)
    """
    # Cap limit at 500 to prevent excessive queries
    limit = min(limit, 500)
    messages = whatsapp_list_messages(
        after=after,
        before=before,
        sender_phone_number=sender_phone_number,
        chat_jid=chat_jid,
        query=query,
        limit=limit,
        page=page,
        include_context=include_context,
        context_before=context_before,
        context_after=context_after,
        sort_by=sort_by,
    )
    return messages


@apps.tool(resource_uri=CLIENT_URI, meta=openai_alias(CLIENT_URI), title="List chats", annotations=READS)
def list_chats(
    query: str | None = None,
    limit: int = 50,
    page: int = 0,
    include_last_message: bool = True,
    sort_by: str = "last_active",
) -> list[dict[str, Any]]:
    """Get WhatsApp chats matching specified criteria.

    Args:
        query: Search term to filter chats by name or JID
        limit: Max chats to return (default 50, max 200)
        page: Page number for pagination (default 0)
        include_last_message: Include the last message in each chat (default True)
        sort_by: "last_active" (default, most recent first) or "name" (alphabetical)
    """
    # Cap limit at 200 to prevent excessive queries
    limit = min(limit, 200)
    chats = whatsapp_list_chats(
        query=query, limit=limit, page=page, include_last_message=include_last_message, sort_by=sort_by
    )
    return chats


oauth_config = OAuthConfig.from_environment()
mcp = WhatsAppServer(
    "whatsapp",
    extensions=[apps],
    auth=auth_settings(oauth_config),
    token_verifier=JWTTokenVerifier(oauth_config),
    middleware=[SubjectTenantMiddleware()],
)


@mcp.tool(title="Search WhatsApp contacts", annotations=READS)
def search_contacts(query: str) -> list[dict[str, Any]]:
    """Search WhatsApp contacts by name or phone number.

    Args:
        query: Search term to match against contact names or phone numbers
    """
    contacts = whatsapp_search_contacts(query)
    return contacts


@mcp.tool(title="Read a WhatsApp contact", annotations=READS)
def get_contact(
    identifier: str | None = None,
    phone_number: str | None = None,
    phone: str | None = None,
) -> dict[str, Any]:
    """Look up a WhatsApp contact by phone number, LID, or full JID.

    Automatically detects the identifier type and queries appropriately.

    Args:
        identifier: Phone number, LID, or full JID. Examples:
                    - "12025551234" (phone number)
                    - "35047067385985" (LID - numeric)
                    - "12025551234@s.whatsapp.net" (phone JID)
                    - "184125298348272@lid" (LID JID)
        phone_number: Backward-compatible alias for `identifier`.
        phone: Backward-compatible alias for `identifier` (matches README parameter name).

    Returns:
        Dictionary with jid, name, display_name, is_lid, and resolved status
    """
    if identifier is None:
        identifier = phone_number
    if identifier is None:
        identifier = phone
    if identifier is None:
        raise ValueError("Missing required argument: identifier (or phone_number / phone)")

    identifier = identifier.strip()
    if not identifier:
        raise ValueError("identifier must be non-empty")

    # Detect identifier type and normalize to JID.
    bare_numeric_digits: str | None = None
    if "@" in identifier:
        # Already a JID - use as-is
        jid = identifier
        is_lid = jid.endswith("@lid") or jid.split("@", 1)[-1] == "lid"
    else:
        digits = "".join(c for c in identifier if c.isdigit())
        if digits:
            # LIDs can overlap phone-number lengths, so bare numeric inputs try phone first.
            jid = f"{digits}@s.whatsapp.net"
            is_lid = False
            if identifier.isdigit():
                bare_numeric_digits = digits
        else:
            # Non-numeric and not a JID; try as-is.
            jid = identifier
            is_lid = False

    jid_user = jid.split("@", 1)[0]

    display_name: str | None = None
    resolved = False

    # Prefer chats table lookup via get_chat (works for both phone and LID contacts).
    candidates: list[tuple[str, bool]] = [(jid, is_lid)]
    if bare_numeric_digits:
        candidates.append((f"{bare_numeric_digits}@lid", True))

    chat = None
    for candidate_jid, candidate_is_lid in candidates:
        chat = whatsapp_get_chat(candidate_jid, include_last_message=False)
        if chat:
            jid = candidate_jid
            is_lid = candidate_is_lid
            jid_user = jid.split("@", 1)[0]
            break

    if chat and chat.get("name"):
        display_name = chat["name"]
        resolved = display_name not in (jid, jid_user)
    else:
        # Fallback: best-effort sender-name resolution (may use fuzzy LIKE lookup).
        display_name = whatsapp_get_sender_name(jid)
        resolved = display_name not in (jid, jid_user, identifier)

    return {
        "identifier": identifier,
        "jid": jid,
        "phone_number": jid_user if not is_lid else None,
        "lid": jid_user if is_lid else None,
        "name": display_name if resolved else jid_user,
        "display_name": display_name,
        "is_lid": is_lid,
        "resolved": resolved,
    }


@mcp.tool(title="Read a chat", annotations=READS)
def get_chat(chat_jid: str, include_last_message: bool = True) -> dict[str, Any]:
    """Get WhatsApp chat metadata by JID.

    Args:
        chat_jid: The JID of the chat to retrieve
        include_last_message: Whether to include the last message (default True)
    """
    chat = whatsapp_get_chat(chat_jid, include_last_message)
    return chat


@mcp.tool(title="Find the chat with a contact", annotations=READS)
def get_direct_chat_by_contact(sender_phone_number: str) -> dict[str, Any]:
    """Get WhatsApp chat metadata by sender phone number.

    Args:
        sender_phone_number: The phone number to search for
    """
    chat = whatsapp_get_direct_chat_by_contact(sender_phone_number)
    return chat


@mcp.tool(title="List a contact's chats", annotations=READS)
def get_contact_chats(jid: str, limit: int = 20, page: int = 0) -> list[dict[str, Any]]:
    """Get all WhatsApp chats involving the contact.

    Args:
        jid: The contact's JID to search for
        limit: Maximum number of chats to return (default 20)
        page: Page number for pagination (default 0)
    """
    chats = whatsapp_get_contact_chats(jid, limit, page)
    return chats


@mcp.tool(title="Last message with a contact", annotations=READS)
def get_last_interaction(jid: str) -> dict[str, Any]:
    """Get most recent WhatsApp message involving the contact.

    Args:
        jid: The JID of the contact to search for

    Returns:
        Message dictionary with id, timestamp, sender, content, etc. or empty dict if not found.
    """
    message = whatsapp_get_last_interaction(jid)
    return message if message else {}


@mcp.tool(title="Read around a message", annotations=READS)
def get_message_context(message_id: str, before: int = 5, after: int = 5) -> dict[str, Any]:
    """Get context around a specific WhatsApp message.

    Args:
        message_id: The ID of the message to get context for
        before: Number of messages to include before the target message (default 5)
        after: Number of messages to include after the target message (default 5)
    """
    context = whatsapp_get_message_context(message_id, before, after)
    return {
        "message": msg_to_dict(context.message),
        "before": [msg_to_dict(message) for message in context.before],
        "after": [msg_to_dict(message) for message in context.after],
    }


@mcp.tool(title="Send a WhatsApp message", annotations=SENDS, meta=sends("message"))
def send_message(
    recipient: str,
    message: str,
    quoted_message_id: str = "",
    quoted_sender_jid: str = "",
    quoted_content: str = "",
) -> dict[str, Any]:
    """Send a WhatsApp message to a person or group. For group chats use the JID.

    Args:
        recipient: The recipient - either a phone number with country code but no + or other symbols,
                 or a JID (e.g., "123456789@s.whatsapp.net" or a group JID like "123456789@g.us")
        message: The message text to send
        quoted_message_id: ID of the message to reply to (optional). When set, the sent
                           message will appear as a quoted reply in WhatsApp.
        quoted_sender_jid: Full JID of the author of the quoted message. Required for
                           group replies so WhatsApp renders the correct attribution.
        quoted_content: Text content of the quoted message, used for the reply preview.
                        Only plain text is supported; media previews are not included.

    Returns:
        A dictionary with success true and a status message. A send that failed is an error whose
        `effect` says what happened: "none", nothing went out; "unknown", it may have gone out, so
        do not send it again before checking the chat.
    """
    status = whatsapp_send_message(recipient, message, quoted_message_id, quoted_sender_jid, quoted_content)
    return {"success": True, "message": status}


@mcp.tool(title="React to a message", annotations=SENDS, meta=sends())
def send_reaction(
    recipient: str,
    message_id: str,
    emoji: str,
    from_me: bool = False,
    sender_jid: str = "",
) -> dict[str, Any]:
    """Send (or remove) a reaction to a WhatsApp message.

    Args:
        recipient: The chat JID the message belongs to (e.g., "12025551234@s.whatsapp.net"
                   or a group JID like "123456789@g.us")
        message_id: The ID of the message to react to
        emoji: The reaction emoji (e.g., "👍"). Pass an empty string to remove the reaction.
        from_me: Whether the original message was sent by the current user (default False)
        sender_jid: JID of the original message sender — required for group messages when
                    from_me is False so the bridge can build the correct WhatsApp key

    Returns:
        A dictionary with success true and a status message. A send that failed is an error whose
        `effect` says what happened: "none", nothing went out; "unknown", it may have gone out, so
        do not send it again before checking the chat.
    """
    status = whatsapp_send_reaction(recipient, message_id, emoji, from_me, sender_jid)
    return {"success": True, "message": status}


@mcp.tool(title="Send a file", annotations=SENDS, meta=sends())
def send_file(recipient: str, media_path: str) -> dict[str, Any]:
    """Send a file such as a picture, raw audio, video or document via WhatsApp to the specified recipient. For group messages use the JID.

    Args:
        recipient: The recipient - either a phone number with country code but no + or other symbols,
                 or a JID (e.g., "123456789@s.whatsapp.net" or a group JID like "123456789@g.us")
        media_path: The absolute path to the media file to send (image, video, document)

    Returns:
        A dictionary with success true and a status message. A send that failed is an error whose
        `effect` says what happened: "none", nothing went out; "unknown", it may have gone out, so
        do not send it again before checking the chat.
    """
    return {"success": True, "message": whatsapp_send_file(recipient, media_path)}


@mcp.tool(title="Send a voice message", annotations=SENDS, meta=sends())
def send_audio_message(recipient: str, media_path: str) -> dict[str, Any]:
    """Send any audio file as a WhatsApp audio message to the specified recipient. For group messages use the JID. If it errors due to ffmpeg not being installed, use send_file instead.

    Args:
        recipient: The recipient - either a phone number with country code but no + or other symbols,
                 or a JID (e.g., "123456789@s.whatsapp.net" or a group JID like "123456789@g.us")
        media_path: The absolute path to the audio file to send (will be converted to Opus .ogg if it's not a .ogg file)

    Returns:
        A dictionary with success true and a status message. A send that failed is an error whose
        `effect` says what happened: "none", nothing went out; "unknown", it may have gone out, so
        do not send it again before checking the chat.
    """
    return {"success": True, "message": whatsapp_audio_voice_message(recipient, media_path)}


@mcp.tool(title="Download a file", annotations=SAVES)
def download_media(message_id: str, chat_jid: str) -> CallToolResult:
    """Download the media of a received WhatsApp message.

    Returns JSON with the file's name, MIME type, size and file path, plus a resource
    link a client reads the bytes back through. The path is where the bridge stored
    the file, inside this server's container; send_file accepts it only when
    WHATSAPP_MEDIA_ROOTS includes the bridge's store directory.

    Args:
        message_id: The ID of the message containing the media
        chat_jid: The JID of the chat containing the message
    """
    return media_files.download_result(message_id, chat_jid)


@mcp.resource(media_files.MEDIA_URI_TEMPLATE, name="whatsapp-media", mime_type=media_files.OCTET_STREAM)
def read_media(chat_jid: str, message_id: str) -> bytes:
    """The bytes of a message's media: the file download_media linked to, up to 25 MiB."""
    return media_files.read_bytes(message_id, chat_jid)


@mcp.tool(title="Show an image", annotations=READS)
def get_media_data(message_id: str, chat_jid: str) -> dict[str, Any]:
    """Return a message's image as a data: URL, for a rendered view to display.

    `download_media` gives back a path inside this container, which a browser can
    neither open nor fetch, so a view could only ever show a placeholder where a
    photo belongs. This carries the bytes in the result instead.

    Read-only, and images only: nothing is sent, nothing is modified, and a file
    that is not an image a view can paint -- or that is over the inline cap -- is
    refused with the reason rather than silently returned as a blank.

    Args:
        message_id: The ID of the message containing the media
        chat_jid: The JID of the chat containing the message

    Returns:
        On success the mime type, the byte count and a `data:` URL; otherwise
        `success: False` and a `reason` of unavailable, not_inlinable, too_large or
        unreadable.
    """
    return whatsapp_media_data_url(message_id, chat_jid)


def shutdown_handler(signum, frame):
    """Handle shutdown signals gracefully to prevent zombie processes."""
    sys.exit(0)


if __name__ == "__main__":
    # Register signal handlers for clean shutdown
    signal.signal(signal.SIGINT, shutdown_handler)
    signal.signal(signal.SIGTERM, shutdown_handler)
    # This fork is a remote MCP and exposes current stateless Streamable HTTP only.
    try:
        transport = resolve_transport(os.getenv("WHATSAPP_MCP_TRANSPORT"))
        run_kwargs = resolve_run_kwargs(
            transport,
            host=os.getenv("WHATSAPP_MCP_HOST"),
            port=os.getenv("WHATSAPP_MCP_PORT"),
            allowed_hosts=os.getenv("WHATSAPP_MCP_ALLOWED_HOSTS"),
            allowed_origins=os.getenv("WHATSAPP_MCP_ALLOWED_ORIGINS"),
        )
    except ValueError as exc:
        raise SystemExit(str(exc)) from None

    print(
        f"WhatsApp MCP server listening on {run_kwargs['host']}:{run_kwargs['port']} via {transport} (stateless)",
        file=sys.stderr,
    )

    mcp.run(transport, **run_kwargs)
