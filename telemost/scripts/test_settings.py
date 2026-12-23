#!/usr/bin/env python3
"""Tests for Telemost organization settings client and CLI."""

from __future__ import annotations

import json
import os
import sys
from types import SimpleNamespace

import pytest
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from telemost.lib import client as telemost_client
from telemost.scripts import settings as settings_cli

TEST_ORG_ID = 1234567


class FakeResponse(requests.Response):
    def __init__(self, status_code: int, payload=None):
        super().__init__()
        self.status_code = status_code
        self._content = json.dumps(payload).encode("utf-8") if payload is not None else b""


class FakeSession(requests.Session):
    def __init__(self, responses):
        super().__init__()
        self.responses = list(responses)
        self.calls = []

    def request(self, method, url, *args, **kwargs):
        self.calls.append({"method": method, "url": url, "headers": kwargs.get("headers") or {}, "json": kwargs.get("json"), "params": kwargs.get("params")})
        if not self.responses:
            raise AssertionError("Unexpected request with no queued response")
        return self.responses.pop(0)


@pytest.fixture(autouse=True)
def stub_token(monkeypatch, tmp_path, request):
    data_dir = tmp_path / "yandex-data"
    token_path = data_dir / "auth" / "acct.token"
    token_path.parent.mkdir(parents=True, exist_ok=True)
    token_path.write_text(
        json.dumps(
            {
                "email": "user@example.com",
                "secret": {"client_id": "telemost-client"},
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(
        telemost_client,
        "load_runtime_context",
        lambda _path, **_: SimpleNamespace(
            data_dir=data_dir,
            config={
                "urls": {},
                "oauth_apps": {
                    "catalog": {
                        "telemost": {
                            "client_id": "telemost-client",
                            "scopes": getattr(request, "param", [
                                "telemost-api:organization_settings.read",
                                "telemost-api:organization_settings.update",
                            ]),
                        },
                    },
                },
            },
        ),
    )


def test_get_org_settings_requires_explicit_org_id():
    client = telemost_client.YandexTelemostClient("acct", session=FakeSession([]))
    with pytest.raises(telemost_client.TelemostError, match="Organization ID is required"):
        client.get_org_settings()


@pytest.mark.parametrize("stub_token", [[
    "telemost-api:conferences.read", "telemost-api:conferences.update"
]], indirect=True)
def test_conference_permissions_cannot_access_org_settings(stub_token):
    session = FakeSession([])
    client = telemost_client.YandexTelemostClient("acct", session=session)
    with pytest.raises(telemost_client.TelemostError):
        client.get_org_settings(org_id=TEST_ORG_ID)
    with pytest.raises(telemost_client.TelemostError):
        client.update_org_settings({"waiting_room_level_adhoc": {"value": "PUBLIC"}}, org_id=TEST_ORG_ID)
    assert not session.calls


@pytest.mark.parametrize("stub_token", [["telemost-api:organization_settings.update"]], indirect=True)
def test_update_permission_cannot_read_org_settings(stub_token):
    session = FakeSession([])
    client = telemost_client.YandexTelemostClient("acct", session=session)
    with pytest.raises(telemost_client.TelemostError):
        client.get_org_settings(org_id=TEST_ORG_ID)
    assert not session.calls


@pytest.mark.parametrize("stub_token", [["telemost-api:organization_settings.read"]], indirect=True)
def test_read_permission_cannot_update_org_settings(stub_token):
    session = FakeSession([])
    client = telemost_client.YandexTelemostClient("acct", session=session)
    with pytest.raises(telemost_client.TelemostError):
        client.update_org_settings({"waiting_room_level_adhoc": {"value": "PUBLIC"}}, org_id=TEST_ORG_ID)
    assert not session.calls


def test_get_org_settings_uses_explicit_org_id():
    session = FakeSession([
        FakeResponse(200, {"waiting_room_level_adhoc": {"value": "PUBLIC"}}),
    ])
    client = telemost_client.YandexTelemostClient("acct", session=session)
    result = client.get_org_settings(org_id=TEST_ORG_ID)
    assert result["org_id"] == TEST_ORG_ID
    assert session.calls[0]["method"] == "GET"
    assert session.calls[0]["url"].endswith(f"/organizations/{TEST_ORG_ID}/settings")


def test_update_org_settings_normalizes_payload():
    session = FakeSession([
        FakeResponse(
            200,
            {
                "waiting_room_level_adhoc": {"value": "PUBLIC"},
                "cloud_recording_allowed_roles": {"value": ["OWNER"]},
            },
        )
    ])
    client = telemost_client.YandexTelemostClient("acct", session=session)
    payload = client.build_org_settings_payload(
        waiting_room_level_adhoc="public",
        cloud_recording_allowed_roles=["owner"],
    )
    result = client.update_org_settings(payload, org_id=TEST_ORG_ID)
    assert result["org_id"] == TEST_ORG_ID
    assert session.calls[0]["method"] == "PUT"
    assert session.calls[0]["json"] == {
        "waiting_room_level_adhoc": {"value": "PUBLIC"},
        "cloud_recording_allowed_roles": {"value": ["OWNER"]},
    }


def test_update_org_settings_preserves_unknown_fields_from_file_payload():
    session = FakeSession([
        FakeResponse(
            200,
            {
                "is_incoming_phone_calls_turned_on": True,
                "waiting_room_level_calendar": {"value": "PUBLIC"},
            },
        )
    ])
    client = telemost_client.YandexTelemostClient("acct", session=session)
    payload = client.build_org_settings_payload(
        file_payload={
            "is_incoming_phone_calls_turned_on": True,
            "waiting_room_level_calendar": {"value": "PUBLIC"},
        }
    )
    client.update_org_settings(payload, org_id=TEST_ORG_ID)
    assert session.calls[0]["json"] == {
        "is_incoming_phone_calls_turned_on": True,
        "waiting_room_level_calendar": {"value": "PUBLIC"},
    }


def test_invalid_org_role_rejected():
    client = telemost_client.YandexTelemostClient("acct", session=FakeSession([]))
    with pytest.raises(ValueError):
        client.build_org_settings_payload(cloud_recording_allowed_roles=["ADMIN"])


def test_settings_cli_get(monkeypatch, capsys):
    class StubClient:
        def __init__(self, account):
            self.account = account

        def get_org_settings(self, *, org_id=None):
            return {"org_id": org_id or TEST_ORG_ID, "waiting_room_level_adhoc": {"value": "PUBLIC"}}

    monkeypatch.setattr(settings_cli, "YandexTelemostClient", StubClient)
    monkeypatch.setattr(
        sys,
        "argv",
        ["settings.py", "get", "--account", "acct", "--org-id", str(TEST_ORG_ID)],
    )
    code = settings_cli.main()
    out = json.loads(capsys.readouterr().out)
    assert code == 0
    assert out["org_id"] == TEST_ORG_ID


def test_settings_cli_update_from_flags(monkeypatch, capsys):
    captured = {}

    class StubClient:
        def __init__(self, account):
            self.account = account

        def build_org_settings_payload(self, **kwargs):
            captured["build"] = kwargs
            return {"waiting_room_level_calendar": {"value": "ADMINS"}}

        def update_org_settings(self, payload, *, org_id=None):
            captured["payload"] = payload
            captured["org_id"] = org_id
            return {"org_id": org_id or TEST_ORG_ID, **payload}

    monkeypatch.setattr(settings_cli, "YandexTelemostClient", StubClient)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "settings.py",
            "update",
            "--account",
            "acct",
            "--org-id",
            str(TEST_ORG_ID),
            "--waiting-room-calendar",
            "ADMINS",
        ],
    )
    code = settings_cli.main()
    out = json.loads(capsys.readouterr().out)
    assert code == 0
    assert captured["payload"] == {"waiting_room_level_calendar": {"value": "ADMINS"}}
    assert captured["org_id"] == TEST_ORG_ID
    assert out["waiting_room_level_calendar"]["value"] == "ADMINS"
