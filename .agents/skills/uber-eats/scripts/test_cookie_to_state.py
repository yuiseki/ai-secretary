"""Tests for cookie_to_state.py. Run: python3 -m pytest -q test_cookie_to_state.py"""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from cookie_to_state import convert  # noqa: E402


def test_maps_same_site_and_drops_extension_fields():
    cookies = [
        {"id": 1, "name": "a", "value": "1", "domain": ".ubereats.com", "path": "/",
         "sameSite": "no_restriction", "expirationDate": 1999999999.5, "hostOnly": False},
        {"name": "b", "value": "2", "domain": ".ubereats.com", "path": "/", "sameSite": "lax"},
        {"name": "c", "value": "3", "domain": ".ubereats.com", "path": "/", "sameSite": "strict"},
        {"name": "d", "value": "4", "domain": ".ubereats.com", "path": "/"},
    ]
    state = convert(cookies)
    assert state["origins"] == []
    by_name = {c["name"]: c for c in state["cookies"]}
    assert by_name["a"]["sameSite"] == "None"
    assert by_name["b"]["sameSite"] == "Lax"
    assert by_name["c"]["sameSite"] == "Strict"
    assert by_name["d"]["sameSite"] == "Lax"
    assert by_name["a"]["expires"] == 1999999999.5
    assert "expires" not in by_name["b"]
    for c in state["cookies"]:
        assert set(c) <= {"name", "value", "domain", "path", "secure", "httpOnly", "sameSite", "expires"}


def test_skips_entries_without_name_or_value():
    state = convert([{"name": "x"}, {"value": "y"}, {"name": "ok", "value": "1", "domain": "d", "path": "/"}])
    assert [c["name"] for c in state["cookies"]] == ["ok"]


def test_cli_writes_state_file(tmp_path):
    src = tmp_path / "in.json"
    dst = tmp_path / "out" / "state.json"
    src.write_text(json.dumps([{"name": "a", "value": "1", "domain": "d", "path": "/"}]))
    subprocess.run([sys.executable, str(HERE / "cookie_to_state.py"), str(src), str(dst)], check=True)
    assert json.loads(dst.read_text())["cookies"][0]["name"] == "a"
