"""What the tools declare on the wire, and how a send that failed is reported.

The declarations are read from a raw `tools/list` over streamable HTTP, and every send goes
through a real MCP client to a fake bridge on a real socket: what the bridge received before
the answer was lost is the whole difference between "nothing went out" and "it may have".
"""

import json
import logging
import re
import socket
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import httpx2
import pytest
from mcp import Client
from mcp.server.auth.provider import AccessToken
from mcp_types import TextContent

import audio
import main
import tenant_context
import whatsapp_actions

TENANT = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
PHONE = "393331234567"
DM = "393331234567@s.whatsapp.net"
GROUP = "120363012345678901@g.us"
TEXT = "the secret plan"
SENDS = {"send_message", "send_file", "send_audio_message", "send_reaction"}
PROTOCOLS = ["2024-11-05", "2025-03-26", "2025-11-25", "2026-07-28"]


@pytest.fixture(autouse=True)
def signed_in(monkeypatch):
    monkeypatch.setattr(
        tenant_context,
        "get_access_token",
        lambda: AccessToken(token="token", client_id="client", scopes=["mcp:tools"], subject=TENANT),
    )


class FakeBridge:
    """A bridge that answers each request with `status` and `body`, after `delay` seconds.

    `status = None` takes the whole request and closes the connection without a word.
    """

    def __init__(self):
        self.status: int | None = 200
        self.body: object = {"success": True, "message": f"Message sent to {PHONE}"}
        self.delay = 0.0
        self.requests: list[tuple[str, dict]] = []
        bridge = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                bridge.requests.append((self.path, payload))
                time.sleep(bridge.delay)
                if bridge.status is None:
                    self.connection.shutdown(socket.SHUT_RDWR)
                    self.close_connection = True
                    return
                raw = bridge.body if isinstance(bridge.body, bytes) else json.dumps(bridge.body).encode()
                try:
                    self.send_response(bridge.status)
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    self.wfile.write(raw)
                except OSError:
                    pass  # the caller had stopped waiting

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/api"
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture
def bridge(monkeypatch):
    fake = FakeBridge()
    monkeypatch.setattr(whatsapp_actions, "WHATSAPP_API_BASE_URL", fake.url)
    yield fake
    fake.close()


@pytest.fixture
def media(tmp_path):
    path = tmp_path / "voice.ogg"
    path.write_bytes(b"OggS")
    return str(path)


def _arguments(tool: str, media_path: str) -> dict:
    return {
        "send_message": {"recipient": DM, "message": TEXT},
        "send_file": {"recipient": DM, "media_path": media_path},
        "send_audio_message": {"recipient": DM, "media_path": media_path},
        "send_reaction": {"recipient": DM, "message_id": "3EB0", "emoji": "👍", "sender_jid": DM},
    }[tool]


async def _call(tool: str, arguments: dict, mode: str = "auto"):
    async with Client(main.mcp, mode=mode) as client:
        return await client.call_tool(tool, arguments)


async def _failure(tool: str, arguments: dict, mode: str = "auto") -> dict:
    """The error envelope of a call, decoded the way Aura decodes it: the whole text is one JSON object."""
    result = await _call(tool, arguments, mode)
    assert result.is_error is True
    [block] = result.content
    assert isinstance(block, TextContent)
    envelope = json.loads(block.text)
    assert set(envelope) == {"outcome", "code", "message", "effect"}
    assert envelope["outcome"] == ("rejected" if envelope["effect"] == "none" else "error")
    for private in (TEXT, PHONE, GROUP.split("@")[0]):
        assert private not in block.text
    return envelope


# --- What the tools declare -------------------------------------------------


async def _over_http(monkeypatch, protocol: str, method: str, **params) -> dict:
    """The raw JSON result of one request over streamable HTTP, as a remote client gets it."""

    async def verify(_self, _token):
        return AccessToken(
            token="token",
            client_id="client",
            scopes=["mcp:tools"],
            subject=TENANT,
            resource=main.oauth_config.resource,
        )

    monkeypatch.setattr(main.JWTTokenVerifier, "verify_token", verify)
    headers = {
        "Authorization": "Bearer token",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": protocol,
    }
    if protocol == "2026-07-28":
        headers["Mcp-Method"] = method
        if "name" in params:
            headers["Mcp-Name"] = params["name"]
        params["_meta"] = {
            "io.modelcontextprotocol/protocolVersion": protocol,
            "io.modelcontextprotocol/clientInfo": {"name": "test", "version": "0"},
            "io.modelcontextprotocol/clientCapabilities": {},
        }
    app = main.mcp.streamable_http_app(stateless_http=True, json_response=True)
    transport = httpx2.ASGITransport(app=app)
    async with app.router.lifespan_context(app), httpx2.AsyncClient(transport=transport) as http:
        response = await http.post(
            "http://127.0.0.1:8080/mcp",
            headers=headers,
            json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
        )
    assert response.status_code == 200, response.text
    return response.json()["result"]


async def _tools_on_the_wire(monkeypatch, protocol: str) -> dict[str, dict]:
    listed = await _over_http(monkeypatch, protocol, "tools/list")
    return {tool["name"]: tool for tool in listed["tools"]}


@pytest.mark.parametrize("protocol", PROTOCOLS)
async def test_the_sends_name_their_recipient_and_their_text_under_meta(monkeypatch, protocol):
    tools = await _tools_on_the_wire(monkeypatch, protocol)

    declared = {name: tool["_meta"] for name, tool in tools.items() if "recipient_fields" in tool.get("_meta", {})}
    assert declared == {
        "send_message": {"recipient_fields": ["recipient"], "message_fields": ["message"]},
        "send_file": {"recipient_fields": ["recipient"], "message_fields": []},
        "send_audio_message": {"recipient_fields": ["recipient"], "message_fields": []},
        "send_reaction": {"recipient_fields": ["recipient"], "message_fields": []},
    }
    for name, meta in declared.items():
        assert {*meta["recipient_fields"], *meta["message_fields"]} <= set(tools[name]["inputSchema"]["properties"])


@pytest.mark.parametrize("protocol", PROTOCOLS)
async def test_every_tool_says_what_it_does(monkeypatch, protocol):
    tools = await _tools_on_the_wire(monkeypatch, protocol)

    for name, tool in tools.items():
        if name in SENDS:
            expected = {"destructiveHint": True, "openWorldHint": True}
        elif name == "download_media":
            # Aura asks before a write that is neither idempotent nor closed-world, whatever
            # destructiveHint says, so "not destructive" alone would put a card on a download.
            expected = {"destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
        else:
            expected = {"readOnlyHint": True, "openWorldHint": False}
        assert tool["annotations"] == expected, name


async def test_every_tool_has_its_own_short_title(monkeypatch):
    tools = await _tools_on_the_wire(monkeypatch, "2026-07-28")

    titles = {name: tool["title"] for name, tool in tools.items()}
    assert len(set(titles.values())) == len(titles) == 15
    assert max(map(len, titles.values())) <= 32
    # A client lists these beside a mail server's, which also sends messages and has contacts.
    assert titles["send_message"] == "Send a WhatsApp message"
    for name in ("list_messages", "search_contacts", "get_contact"):
        assert "WhatsApp" in titles[name], name


# --- A send that worked -----------------------------------------------------


@pytest.mark.parametrize("mode", ["legacy", "auto"])
@pytest.mark.parametrize("recipient", [PHONE, DM, GROUP, "123456789012345@lid"])
async def test_a_message_sent_keeps_its_result(bridge, recipient, mode):
    result = await _call("send_message", {"recipient": recipient, "message": TEXT}, mode)

    expected = {"success": True, "message": f"Message sent to {PHONE}"}
    assert result.is_error is False
    assert result.structured_content == expected
    assert json.loads(result.content[0].text) == expected
    assert bridge.requests == [("/api/send", {"recipient": recipient, "message": TEXT})]


async def test_a_reaction_sent_keeps_its_result(bridge, media):
    bridge.body = {"ok": True}

    result = await _call("send_reaction", _arguments("send_reaction", media))

    assert result.structured_content == {"success": True, "message": "Reaction sent"}


# --- A send that failed, as a remote client reads it -------------------------


@pytest.mark.parametrize("protocol", PROTOCOLS)
@pytest.mark.parametrize(
    ("answer", "expected"),
    [
        ({"code": "not_connected", "effect": "none"}, ("rejected", "not_connected", "none")),
        ({"code": "timed_out", "effect": "unknown"}, ("error", "unconfirmed", "unknown")),
    ],
)
async def test_a_failed_send_over_http(monkeypatch, bridge, media, protocol, answer, expected):
    bridge.status, bridge.body = 500, {"success": False, "message": f"{DM}: {TEXT}"} | answer

    result = await _over_http(
        monkeypatch, protocol, "tools/call", name="send_message", arguments=_arguments("send_message", media)
    )

    assert result["isError"] is True
    [block] = result["content"]
    envelope = json.loads(block["text"])
    assert (envelope["outcome"], envelope["code"], envelope["effect"]) == expected
    assert len(bridge.requests) == 1
    assert TEXT not in json.dumps(result) and PHONE not in json.dumps(result)


# --- Nothing went out -------------------------------------------------------


@pytest.mark.parametrize("mode", ["legacy", "auto"])
@pytest.mark.parametrize(
    ("tool", "change"),
    [
        ("send_message", {"recipient": ""}),
        ("send_message", {"recipient": "  "}),
        ("send_message", {"message": ""}),
        ("send_file", {"recipient": ""}),
        ("send_file", {"media_path": ""}),
        ("send_file", {"media_path": "/nowhere/file.pdf"}),
        ("send_audio_message", {"recipient": ""}),
        ("send_audio_message", {"media_path": "/nowhere/voice.mp3"}),
        ("send_reaction", {"recipient": ""}),
        ("send_reaction", {"message_id": ""}),
        ("send_reaction", {"recipient": GROUP, "sender_jid": ""}),
    ],
)
async def test_a_call_that_names_too_little_never_reaches_the_bridge(bridge, media, tool, change, mode):
    envelope = await _failure(tool, _arguments(tool, media) | change, mode)

    assert (envelope["code"], envelope["effect"]) == ("invalid_arguments", "none")
    assert bridge.requests == []


@pytest.mark.parametrize("mode", ["legacy", "auto"])
@pytest.mark.parametrize(
    ("arguments", "field"),
    [
        ({"recipient": DM}, "message"),
        ({"message": TEXT}, "recipient"),
        ({"recipient": 393331234567, "message": TEXT}, "recipient"),
        ({"recipient": [DM], "message": TEXT}, "recipient"),
    ],
    ids=["no-message", "no-recipient", "number", "list"],
)
async def test_arguments_the_schema_refuses_come_back_unrepeated(bridge, caplog, arguments, field, mode):
    """The SDK's own error quotes the rejected values, and a client that cannot read it as a
    refusal has to assume that the message may have gone out."""
    with caplog.at_level(logging.INFO):
        envelope = await _failure("send_message", arguments, mode)

    assert (envelope["code"], envelope["effect"]) == ("invalid_arguments", "none")
    assert f"{field}: " in envelope["message"]
    assert bridge.requests == []
    assert TEXT not in caplog.text and PHONE not in caplog.text


@pytest.mark.parametrize("tool", sorted(SENDS))
async def test_a_bridge_that_is_not_there_sent_nothing(monkeypatch, media, tool):
    with socket.socket() as unused:
        unused.bind(("127.0.0.1", 0))
        port = unused.getsockname()[1]
    monkeypatch.setattr(whatsapp_actions, "WHATSAPP_API_BASE_URL", f"http://127.0.0.1:{port}/api")

    envelope = await _failure(tool, _arguments(tool, media))

    assert (envelope["code"], envelope["effect"]) == ("bridge_unavailable", "none")


async def test_a_server_without_its_bridge_token_sends_nothing(monkeypatch, bridge, media):
    monkeypatch.delenv("WHATSAPP_BRIDGE_TOKEN")

    envelope = await _failure("send_message", _arguments("send_message", media))

    assert (envelope["code"], envelope["effect"]) == ("not_configured", "none")
    assert bridge.requests == []


async def test_audio_that_cannot_be_converted_sends_nothing(monkeypatch, bridge, tmp_path):
    source = tmp_path / "voice.mp3"
    source.write_bytes(b"ID3")

    def broken_ffmpeg(cmd, **kwargs):
        raise subprocess.CalledProcessError(1, cmd, stderr=f"metadata: {TEXT}")

    monkeypatch.setattr(audio.subprocess, "run", broken_ffmpeg)

    envelope = await _failure("send_audio_message", {"recipient": DM, "media_path": str(source)})

    assert (envelope["code"], envelope["effect"]) == ("audio_not_converted", "none")
    assert "send_file" in envelope["message"]
    assert bridge.requests == []


@pytest.mark.parametrize("tool", sorted(SENDS))
@pytest.mark.parametrize("status", [400, 401, 403, 405])
async def test_a_request_the_bridge_refused_sent_nothing(bridge, media, tool, status):
    bridge.status, bridge.body = status, f"Invalid recipient JID: {DM}".encode()

    envelope = await _failure(tool, _arguments(tool, media))

    assert (envelope["code"], envelope["effect"]) == ("refused", "none")


@pytest.mark.parametrize("tool", sorted(SENDS))
async def test_the_bridge_saying_it_did_not_send_is_believed(bridge, media, tool):
    bridge.status = 500
    bridge.body = {
        "success": False,
        "message": f"Not connected, {DM} did not get {TEXT}",
        "code": "not_connected",
        "effect": "none",
    }

    envelope = await _failure(tool, _arguments(tool, media))

    assert (envelope["code"], envelope["effect"]) == ("not_connected", "none")
    assert "not connected" in envelope["message"]


def test_every_code_the_bridge_gives_has_a_sentence():
    sources = Path(__file__).parents[2] / "whatsapp-bridge"
    go = "".join((sources / name).read_text(encoding="utf-8") for name in ("main.go", "send_effect.go"))

    found = re.findall(r'notSent\("(\w+)"|"code": "(\w+)"|return "(\w+)", effectNone', go)
    codes = {code for match in found for code in match if code}

    assert len(codes) >= 7
    assert codes <= set(whatsapp_actions._NOT_SENT)


async def test_a_bridge_code_this_server_does_not_know_keeps_the_effect(bridge, media):
    bridge.status, bridge.body = 500, {"code": f"new {TEXT}", "effect": "none"}

    envelope = await _failure("send_message", _arguments("send_message", media))

    assert (envelope["code"], envelope["effect"]) == ("refused", "none")


# --- It may have gone out ---------------------------------------------------


@pytest.mark.parametrize("tool", sorted(SENDS))
@pytest.mark.parametrize(
    ("status", "body"),
    [
        (500, {"success": False, "message": f"Error sending message to {DM}", "effect": "unknown"}),
        (500, {"success": False, "message": "Not connected to WhatsApp"}),
        (500, {"success": False, "effect": "none of your business"}),
        (500, {"success": False, "effect": ["none"], "code": ["not_connected"]}),
        (500, b"<html>panic</html>"),
        (503, b"HTTPConnectionPool: Read timed out."),
        (200, b"not json"),
        (200, b""),
        (200, b"[]"),
        (200, {"success": False}),
        (200, {}),
        (None, b""),
    ],
)
async def test_a_request_taken_without_a_clear_answer_may_have_gone_out(bridge, media, tool, status, body):
    bridge.status, bridge.body = status, body

    envelope = await _failure(tool, _arguments(tool, media))

    assert (envelope["code"], envelope["effect"]) == ("unconfirmed", "unknown")
    assert len(bridge.requests) == 1


@pytest.mark.parametrize("mode", ["legacy", "auto"])
@pytest.mark.parametrize("tool", sorted(SENDS))
async def test_a_bridge_silent_past_the_limit_may_have_sent(monkeypatch, bridge, media, tool, mode):
    monkeypatch.setattr(whatsapp_actions, "SEND_TIMEOUT_SECONDS", 0.2)
    bridge.delay = 1.0

    started = time.monotonic()
    envelope = await _failure(tool, _arguments(tool, media), mode)

    assert time.monotonic() - started < 0.9
    assert (envelope["code"], envelope["effect"]) == ("unconfirmed", "unknown")
    assert len(bridge.requests) == 1


async def test_a_failure_is_logged_without_who_or_what(bridge, media, caplog, capfd):
    bridge.status, bridge.body = 500, {"message": f"{DM}: {TEXT}"}

    with caplog.at_level(logging.INFO):
        await _failure("send_message", _arguments("send_message", media))

    out, err = capfd.readouterr()
    logged = caplog.text + out + err
    assert "send_message" in logged and "unconfirmed" in logged
    assert TEXT not in logged and PHONE not in logged
