from __future__ import annotations

import os
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def isolate_user_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Keep tests from reading or writing the real user's secret directory."""
    home = tmp_path / "home"
    expanduser = os.path.expanduser

    def expand_test_home(path):
        value = os.fspath(path)
        if value == "~":
            return str(home)
        if isinstance(value, str) and value.startswith("~/"):
            return str(home / value[2:])
        return expanduser(path)

    monkeypatch.setattr(os.path, "expanduser", expand_test_home)
