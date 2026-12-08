"""Fork patch: SELLBIRD_PUBLIC_HOSTS lets a reverse proxy reach the dashboard."""

import pytest
from fastapi.testclient import TestClient

import sellbird.dashboard as dash
from sellbird import dashboard_auth as auth
from tests.test_dashboard_auth import env  # noqa: F401  (fixture)

PUBLIC = "sellbird.example.com"


def test_unset_means_loopback_only(env, monkeypatch):
    monkeypatch.delenv(auth.PUBLIC_HOSTS_ENV, raising=False)
    with TestClient(dash.app, base_url=f"https://{PUBLIC}") as c:
        assert c.get("/api/instance").status_code == 400
    with pytest.raises(dash.DashboardSetupError):
        dash._check_loopback_bind("0.0.0.0")


def test_public_host_accepted_and_token_still_required(env, monkeypatch):
    monkeypatch.setenv(auth.PUBLIC_HOSTS_ENV, f"{PUBLIC}, 127.0.0.1")
    assert auth.public_hosts() == (PUBLIC,)
    with TestClient(dash.app, base_url=f"https://{PUBLIC}") as c:
        assert c.get("/api/instance").status_code == 200
        assert c.get("/api/status").status_code == 401
        ok = c.get("/api/status", headers={"Authorization": f"Bearer {env['token']}",
                                           "Origin": f"https://{PUBLIC}"})
        assert ok.status_code != 401 and ok.status_code != 403
        bad = c.get("/api/status", headers={"Authorization": f"Bearer {env['token']}",
                                            "Origin": f"http://{PUBLIC}"})
        assert bad.status_code == 403
    with TestClient(dash.app, base_url="https://other.example.com") as c:
        assert c.get("/api/instance").status_code == 400


def test_bind_and_url(env, monkeypatch):
    monkeypatch.setenv(auth.PUBLIC_HOSTS_ENV, PUBLIC)
    assert dash._check_loopback_bind("0.0.0.0") == "0.0.0.0"
    with pytest.raises(dash.DashboardSetupError):
        dash._check_loopback_bind("10.0.0.5")
    assert dash.dashboard_url("0.0.0.0", 5555).startswith(f"https://{PUBLIC}/#token=")
