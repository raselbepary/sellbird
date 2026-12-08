"""Fork patch: the MCP server reaching a dashboard on a server."""

import asyncio

import httpx
import pytest

from sellbird import mcp_server as m

TOKEN = "a" * 43
URL = "https://sellbird.example.com"


def test_unset_uses_local(monkeypatch):
    monkeypatch.delenv(m.REMOTE_URL_ENV, raising=False)
    assert m.remote_dashboard() is None


@pytest.mark.parametrize("url,token", [("http://sellbird.example.com", TOKEN), (URL, ""), (URL, "short")])
def test_refuses_plain_http_or_bad_token(monkeypatch, url, token):
    monkeypatch.setenv(m.REMOTE_URL_ENV, url)
    monkeypatch.setenv(m.REMOTE_TOKEN_ENV, token)
    with pytest.raises(m.CoreUnavailable):
        m.remote_dashboard()


def test_requests_go_to_remote_with_agent_token(monkeypatch, tmp_path):
    monkeypatch.setenv(m.REMOTE_URL_ENV, URL + "/")
    monkeypatch.setenv(m.REMOTE_TOKEN_ENV, TOKEN)
    seen = []

    def handler(request):
        seen.append((str(request.url), request.headers.get("authorization")))
        if request.url.path == "/api/instance":
            return httpx.Response(200, json={"instance": "x"})
        return httpx.Response(200, json={"ok": True})

    client = m.CoreClient(tmp_path, transport=httpx.MockTransport(handler))
    assert asyncio.run(client.get("/api/today")) == {"ok": True}
    assert seen[-1] == (URL + "/api/today", f"Bearer {TOKEN}")
    assert not (tmp_path / m.AGENT_TOKEN_NAME).exists()  # no local token made
