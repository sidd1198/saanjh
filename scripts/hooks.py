"""Nonblocking Codex event handlers. Never install or modify the checkout."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMP = Path(tempfile.gettempdir())
PYTHON = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def summary():
    features = json.loads((ROOT / "feature_list.json").read_text(encoding="utf-8"))
    done = {f["id"] for f in features if f["status"] == "passed"}
    task = next(
        (
            f"{f['id']} {f['title']}"
            for f in features
            if f["status"] == "pending" and set(f["depends_on"]) <= done
        ),
        "review blockers and progress",
    )
    lines = (ROOT / "PROGRESS.md").read_text(encoding="utf-8").splitlines()
    last = next((s for s in lines if s.startswith("Last check")), "Last check unavailable")
    return f"SAANJH | Next: {task}. {last[:320]}"


def changes():
    output = subprocess.check_output(
        [
            "git",
            "--no-optional-locks",
            "status",
            "--porcelain=v1",
            "--no-renames",
            "-z",
            "--untracked-files=all",
        ],
        cwd=ROOT,
        timeout=4,
    )
    names = [os.fsdecode(entry[3:]) for entry in output.split(b"\0") if entry]
    return sorted(
        name
        for name in names
        if name.endswith((".py", ".toml", ".csv", ".yaml", ".yml"))
        or name in {"uv.lock", ".python-version", "feature_list.json", ".codex/hooks.json"}
        or name.startswith(".agents/skills/")
    )


def duplicate(event, paths):
    # One digest per session in OS temp. No payload, source or check output is saved.
    session = event.get("session_id")
    if not session or not event.get("turn_id"):
        return False
    token = hashlib.sha256(f"{ROOT}/{session}".encode()).hexdigest()
    marker = TEMP / f"saanjh-{token}.sha256"
    digest = hashlib.sha256(event["turn_id"].encode())
    for name in paths:
        path = ROOT / name
        digest.update(os.fsencode(name))
        if path.is_file() and not path.is_symlink():
            digest.update(path.read_bytes())
    key = digest.hexdigest()
    if marker.is_symlink():
        return False
    if marker.is_file() and marker.read_text() == key:
        return True
    marker.write_text(key)
    return False


def fast_check():
    if not PYTHON.is_file():
        return "Missing .venv. Run python scripts/setup.py manually."
    result = subprocess.run(
        [PYTHON, "-B", ROOT / "scripts/check.py", "fast"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        errors="replace",
        timeout=28,
    )
    if result.returncode:
        return "Fast check failed. " + (result.stdout + result.stderr)[-1200:]
    return None


def handle(event):
    kind = event.get("hook_event_name")
    if kind == "SessionStart":
        return {"hookSpecificOutput": {"hookEventName": kind, "additionalContext": summary()}}
    if kind == "Stop" and not event.get("stop_hook_active", False):
        paths = changes()
        if paths and not duplicate(event, paths):
            error = fast_check()
            if error:
                return {"systemMessage": error}
    return {}


if __name__ == "__main__":
    try:
        response = handle(json.load(sys.stdin))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        response = {
            "systemMessage": f"SAANJH check incomplete: {exc}. Run scripts/check.py fast manually."
        }
    print(json.dumps(response))
