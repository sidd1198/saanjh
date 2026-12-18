"""Bootstrap a fresh Windows checkout without changing PATH or shell policy."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / ".bootstrap" / ("Scripts" if os.name == "nt" else "bin")
UV = BIN / ("uv.exe" if os.name == "nt" else "uv")
PYTHON = BIN / ("python.exe" if os.name == "nt" else "python")


def main():
    os.chdir(ROOT)
    os.environ.update(
        UV_CACHE_DIR=str(ROOT / ".uv-cache"),
        UV_PYTHON_INSTALL_DIR=str(ROOT / ".python-local"),
        UV_PYTHON_INSTALL_REGISTRY="0",
        UV_LINK_MODE="copy",
        UV_HTTP_TIMEOUT="180",
    )
    if not UV.exists():
        if not PYTHON.exists():
            subprocess.run([sys.executable, "-m", "venv", ".bootstrap"], check=True)
        subprocess.run(
            [PYTHON, "-m", "pip", "install", "--disable-pip-version-check", "uv==0.14.0"],
            check=True,
        )
    subprocess.run([UV, "--version"], check=True)
    current = subprocess.run(
        [UV, "python", "find", "--managed-python", "--no-project", "--system", "3.12"],
        capture_output=True,
    )
    if current.returncode:
        subprocess.run(
            [UV, "python", "install", "3.12", "--no-bin", "--no-registry"], check=True
        )
    subprocess.run([UV, "lock", "--check"], check=True)
    subprocess.run([UV, "sync", "--locked", "--group", "dev"], check=True)


if __name__ == "__main__":
    main()
