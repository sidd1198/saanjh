"""Run from this checkout's existing interpreter. Never sync from a hook."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("fast", "full"))
    mode = parser.parse_args().mode
    commands = [
        ["-m", "ruff", "check", "--no-cache", "."],
        ["-m", "ruff", "format", "--check", "--no-cache", "."],
        [
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "-m",
            "not ui and not integration",
            "--ignore=tests/test_app.py",
        ],
    ]
    if mode == "full":
        commands.extend(
            [
                ["scripts/doctor.py"],
                ["-m", "pytest", "-q", "--cov=saanjh", "--cov-report=term-missing"],
                ["scripts/server_smoke.py"],
            ]
        )
    for command in commands:
        print(">", sys.executable, *command, flush=True)
        result = subprocess.run(
            [sys.executable, "-B", *command],
            cwd=ROOT,
            env={
                **os.environ,
                "PYTHONDONTWRITEBYTECODE": "1",
                "STREAMLIT_BROWSER_GATHER_USAGE_STATS": "false",
            },
        )
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
