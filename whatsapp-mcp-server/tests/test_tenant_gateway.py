import re
import sys
import threading
import time
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest
import requests

import tenant_gateway
import whatsapp_actions
from tenant_context import TENANT_ID_HEADER
from tenant_gateway import (
    DEFAULT_SUPERVISE_SEC,
    SEND_TIMEOUT_SECONDS,
    RuntimeRegistry,
    TenantGatewayHandler,
    _free_port,
    paired_tenants,
    supervise,
    supervise_interval,
)

TEST_IDENTITY = "11111111-1111-4111-8111-111111111111"
BROKEN_IDENTITY = "22222222-2222-4222-8222-222222222222"
TEST_BRIDGE_TOKEN = "bridge-token-for-tests"

# A stand-in for the Go bridge: it says something, then answers /api/status the way
# RuntimeRegistry waits for before it hands the runtime out.
FAKE_BRIDGE = f"""#!{sys.executable}
import os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer

class Status(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"{{}}")

    def log_message(self, *args):
        pass

if "{BROKEN_IDENTITY}" in os.getcwd():
    sys.exit(1)
print("qr_timeout: QR codes stopped before the pairing finished", flush=True)
HTTPServer(("127.0.0.1", int(os.environ["WHATSAPP_BRIDGE_PORT"])), Status).serve_forever()
"""


# On Aura's lab VM (2026-10-14) a bridge served one dead QR code for hours and said why to nobody:
# its output went to /dev/null, so the only way to read it was to read the code. What a bridge
# says reaches the container's log, tagged with the tenant it serves.
def test_a_bridge_says_what_it_does_in_the_container_log(tmp_path, capfd):
    binary = tmp_path / "fake-bridge"
    binary.write_text(FAKE_BRIDGE)
    binary.chmod(0o755)
    registry = RuntimeRegistry(tmp_path / "root", binary, TEST_BRIDGE_TOKEN)
    try:
        registry.get(TEST_IDENTITY)
        deadline = time.monotonic() + 5
        err = ""
        while time.monotonic() < deadline and "qr_timeout" not in err:
            time.sleep(0.05)
            err += capfd.readouterr().err
    finally:
        registry.close()

    assert f"whatsapp-bridge[{TEST_IDENTITY[:8]}]: qr_timeout: QR codes stopped" in err


def _fake_bridge(tmp_path):
    binary = tmp_path / "fake-bridge"
    binary.write_text(FAKE_BRIDGE)
    binary.chmod(0o755)
    return binary


def _pair(root, identity):
    store = root / "tenants" / identity / "store"
    store.mkdir(parents=True)
    (store / "whatsapp.db").write_bytes(b"")


def test_paired_tenants_are_the_stores_that_hold_a_session(tmp_path):
    root = tmp_path / "root"
    _pair(root, TEST_IDENTITY)
    (root / "tenants" / BROKEN_IDENTITY / "store").mkdir(parents=True)
    _pair(root, "not-a-uuid")

    assert paired_tenants(root) == [TEST_IDENTITY]


def test_paired_tenants_of_an_empty_root_is_empty(tmp_path):
    assert paired_tenants(tmp_path / "missing") == []


# On Aura's lab VM (2026-12-01) a bridge ran only after an MCP call reached the gateway, so every
# container restart left the paired account offline until the agent next used a WhatsApp tool:
# messages.db had not been written for a week, and the first read after a restart saw stale chats.
def test_a_paired_tenant_runs_without_a_request(tmp_path):
    root = tmp_path / "root"
    _pair(root, TEST_IDENTITY)
    registry = RuntimeRegistry(root, _fake_bridge(tmp_path), TEST_BRIDGE_TOKEN)
    try:
        registry.ensure_paired()
        assert registry.running(TEST_IDENTITY)
        runtime = registry.get(TEST_IDENTITY)
        first_pid = runtime.process.pid

        runtime.process.kill()
        runtime.process.wait(timeout=5)
        assert not registry.running(TEST_IDENTITY)
        registry.ensure_paired()

        assert registry.running(TEST_IDENTITY)
        assert registry.get(TEST_IDENTITY).process.pid != first_pid
    finally:
        registry.close()


def test_one_tenant_that_cannot_start_does_not_keep_the_others_offline(tmp_path, capfd):
    root = tmp_path / "root"
    _pair(root, BROKEN_IDENTITY)
    _pair(root, TEST_IDENTITY)
    registry = RuntimeRegistry(root, _fake_bridge(tmp_path), TEST_BRIDGE_TOKEN)
    try:
        registry.ensure_paired()
        assert registry.running(TEST_IDENTITY)
        assert not registry.running(BROKEN_IDENTITY)
    finally:
        registry.close()

    assert f"whatsapp-gateway: tenant {BROKEN_IDENTITY[:8]} did not start" in capfd.readouterr().err


def test_supervise_checks_at_once_and_stops_when_asked(tmp_path):
    root = tmp_path / "root"
    _pair(root, TEST_IDENTITY)
    registry = RuntimeRegistry(root, _fake_bridge(tmp_path), TEST_BRIDGE_TOKEN)
    stop = threading.Event()
    worker = threading.Thread(target=supervise, args=(registry, 3600, stop))
    try:
        worker.start()
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and not registry.running(TEST_IDENTITY):
            time.sleep(0.05)
        assert registry.running(TEST_IDENTITY)
    finally:
        stop.set()
        worker.join(timeout=5)
        registry.close()

    assert not worker.is_alive()


def test_supervise_interval_defaults_to_five_minutes(monkeypatch):
    monkeypatch.delenv("WHATSAPP_GATEWAY_SUPERVISE_SEC", raising=False)
    assert supervise_interval() == DEFAULT_SUPERVISE_SEC == 300
    monkeypatch.setenv("WHATSAPP_GATEWAY_SUPERVISE_SEC", "60")
    assert supervise_interval() == 60


@pytest.mark.parametrize("raw", ["0", "-5", "five", "1.5"])
def test_supervise_interval_refuses_a_value_that_is_not_a_positive_whole_second(monkeypatch, raw):
    monkeypatch.setenv("WHATSAPP_GATEWAY_SUPERVISE_SEC", raw)
    with pytest.raises(ValueError, match="WHATSAPP_GATEWAY_SUPERVISE_SEC"):
        supervise_interval()


# A bridge that reads the whole request and closes without an answer.
SILENT_BRIDGE = f"""#!{sys.executable}
import os, socket
from http.server import BaseHTTPRequestHandler, HTTPServer

class Bridge(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"{{}}")

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        self.close_connection = True
        self.connection.shutdown(socket.SHUT_RDWR)

    def log_message(self, *args):
        pass

HTTPServer(("127.0.0.1", int(os.environ["WHATSAPP_BRIDGE_PORT"])), Bridge).serve_forever()
"""


@pytest.fixture
def gateway(tmp_path, monkeypatch):
    """Post a send through a running gateway, whose bridge falls silent once it has the request."""
    binary = tmp_path / "silent-bridge"
    binary.write_text(SILENT_BRIDGE)
    binary.chmod(0o755)
    registry = RuntimeRegistry(tmp_path / "root", binary, TEST_BRIDGE_TOKEN)
    monkeypatch.setattr(TenantGatewayHandler, "registry", registry, raising=False)
    monkeypatch.setattr(TenantGatewayHandler, "token", TEST_BRIDGE_TOKEN, raising=False)
    server = ThreadingHTTPServer(("127.0.0.1", 0), TenantGatewayHandler)
    threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()

    def post(path):
        return requests.post(
            f"http://127.0.0.1:{server.server_address[1]}{path}",
            json={"recipient": "12025551234", "message": "hi"},
            headers={"Authorization": f"Bearer {TEST_BRIDGE_TOKEN}", TENANT_ID_HEADER: TEST_IDENTITY},
            timeout=20,
        )

    post.registry = registry
    yield post
    server.shutdown()
    server.server_close()
    registry.close()


# The MCP server reads these answers: a 503 that does not say whether the bridge got the request
# makes a message that never left look like one that may have.
@pytest.mark.parametrize("failure", [RuntimeError("did not start"), PermissionError("not executable")])
def test_a_bridge_that_did_not_start_sent_nothing(gateway, monkeypatch, failure):
    def fail(_identity):
        raise failure

    monkeypatch.setattr(gateway.registry, "get", fail)

    answer = gateway("/api/send")

    assert answer.status_code == 503
    assert answer.json() == {"error": str(failure), "code": "bridge_unavailable", "effect": "none"}


def test_a_bridge_that_refuses_the_connection_sent_nothing(gateway):
    gateway.registry.get(TEST_IDENTITY).port = _free_port()

    answer = gateway("/api/send")

    assert answer.status_code == 503
    assert (answer.json()["code"], answer.json()["effect"]) == ("bridge_unavailable", "none")


def test_a_bridge_that_took_the_request_and_fell_silent_may_have_sent_it(gateway):
    answer = gateway("/api/send")

    assert answer.status_code == 503
    assert answer.json()["effect"] == "unknown"


def test_a_send_waits_longer_than_any_other_request(gateway, monkeypatch):
    waited = {}
    gateway.registry.get(TEST_IDENTITY)

    def record(method, url, **kwargs):
        waited[url.rsplit("/", 1)[1]] = kwargs["timeout"]
        raise requests.ReadTimeout("read timed out")

    monkeypatch.setattr(tenant_gateway.requests, "request", record)
    # requests.post, which this test calls the gateway with, goes through requests.api.request.
    for path in ("/api/send", "/api/react", "/api/download"):
        assert gateway(path).json()["effect"] == "unknown"

    assert waited == {"send": SEND_TIMEOUT_SECONDS, "react": SEND_TIMEOUT_SECONDS, "download": 65}


def test_each_step_of_a_send_outlasts_the_one_below_it():
    """The inner answer has to arrive first, or a send that worked is reported as unconfirmed."""
    bridge = re.search(
        r"sendWriteTimeout = (\d+) \* time\.Second",
        (Path(__file__).parents[2] / "whatsapp-bridge" / "send_effect.go").read_text(encoding="utf-8"),
    )

    assert int(bridge.group(1)) < SEND_TIMEOUT_SECONDS < whatsapp_actions.SEND_TIMEOUT_SECONDS
