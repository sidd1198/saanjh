import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts import hooks


def test_start_and_recursion_guard():
    info = hooks.handle({"hook_event_name": "SessionStart", "source": "startup"})
    context = info["hookSpecificOutput"]["additionalContext"]
    assert "Next" in context and "Last check" in context
    assert hooks.handle({"hook_event_name": "Stop", "stop_hook_active": True}) == {}


def test_only_relevant_changes(monkeypatch):
    monkeypatch.setattr(hooks, "changes", lambda: [])
    assert hooks.handle({"hook_event_name": "Stop"}) == {}


def test_nonblocking_failure_and_duplicate(monkeypatch, tmp_path):
    monkeypatch.setattr(hooks, "changes", lambda: ["app.py"])
    monkeypatch.setattr(hooks, "TEMP", tmp_path)
    calls = []

    def fail():
        calls.append(True)
        return "Ruff failed"

    monkeypatch.setattr(hooks, "fast_check", fail)
    event = {"hook_event_name": "Stop", "session_id": "test", "turn_id": "1"}
    assert "Ruff failed" in hooks.handle(event)["systemMessage"]
    assert hooks.handle(event) == {}
    assert len(calls) == 1
    assert "decision" not in hooks.handle(dict(event, turn_id="2"))


@pytest.mark.integration
@pytest.mark.parametrize("event", ["SessionStart", "Stop"])
def test_handler_from_subdirectory(event):
    result = subprocess.run(
        [sys.executable, "-B", str(Path("scripts/hooks.py").resolve())],
        cwd="tests",
        input=json.dumps({"hook_event_name": event, "stop_hook_active": False}),
        capture_output=True,
        text=True,
        check=True,
        timeout=40,
    )
    output = json.loads(result.stdout)
    assert "decision" not in output and "systemMessage" not in output, output
    if event == "SessionStart":
        assert output["hookSpecificOutput"]["hookEventName"] == event
