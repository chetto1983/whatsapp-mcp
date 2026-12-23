"""How a tool call that failed is reported to the client.

A failure is an MCP tool error whose whole text is one JSON object:
`{"outcome", "code", "message", "effect"}`. `effect` answers the one question a client has
after a failed send, may I send it again: `none` only when nothing can have gone out,
`unknown` for everything else. The message is always one of this server's own sentences,
because the bridge's and whatsmeow's name the recipient.
"""

import json
import logging
from typing import Any, Literal

import requests
from mcp.server.mcpserver import Context, MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import CallToolResult, InputRequiredResult, TextContent
from pydantic import ValidationError
from urllib3.exceptions import NewConnectionError

logger = logging.getLogger("whatsapp_mcp.tools")

Effect = Literal["none", "unknown"]


class SendError(Exception):
    """A send that failed, with what is known of its effect."""

    def __init__(self, code: str, message: str, effect: Effect):
        super().__init__(message)
        self.code = code
        self.effect = effect


def never_connected(exc: requests.RequestException) -> bool:
    """Whether a request failed before a connection existed to carry it.

    A plain ConnectionError is not enough: requests raises it for a refused connection and
    for one that closed after the whole request was read.
    """
    if isinstance(exc, requests.ConnectTimeout):
        return True
    cause = exc.args[0] if exc.args else None
    return isinstance(getattr(cause, "reason", None), NewConnectionError)


def error_result(error: SendError) -> CallToolResult:
    envelope = {
        "outcome": "rejected" if error.effect == "none" else "error",
        "code": error.code,
        "message": str(error),
        "effect": error.effect,
    }
    return CallToolResult(content=[TextContent(text=json.dumps(envelope))], is_error=True)


class WhatsAppServer(MCPServer):
    """MCPServer that answers a failed call with the envelope above.

    It is done here, and not by raising ToolError in the tool, because the SDK puts
    "Error executing tool <name>: " before a ToolError's text, which is then no longer JSON,
    and because only here can a call whose arguments the schema refused be answered at all:
    the SDK's own text for it quotes the rejected values.
    """

    async def call_tool(
        self, name: str, arguments: dict[str, Any], context: Context[Any, Any] | None = None
    ) -> CallToolResult | InputRequiredResult:
        try:
            return await super().call_tool(name, arguments, context)
        except ToolError as exc:
            cause = exc.__cause__
            # The exact type: a result that failed its output schema has the same cause under
            # UnexpectedToolError, and by then the tool has run.
            if type(exc) is ToolError and isinstance(cause, ValidationError):
                error = SendError("invalid_arguments", _refused_fields(cause), "none")
            elif isinstance(cause, SendError):
                error = cause
            else:
                raise
        logger.warning("Tool %r failed: code=%s effect=%s", name, error.code, error.effect)
        return error_result(error)


def _refused_fields(exc: ValidationError) -> str:
    problems = (f"{'.'.join(map(str, err['loc']))}: {err['msg']}" for err in exc.errors())
    return "The arguments were refused, so nothing was done. " + "; ".join(problems)
