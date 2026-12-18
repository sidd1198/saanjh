"""Probe an isolated loopback server and clean up only its process tree."""

import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener


def main():
    host = "127.0.0.1"
    with socket.socket() as sock:
        sock.bind((host, 0))
        port = sock.getsockname()[1]
    url = f"http://{host}:{port}/_stcore/health"
    opener = build_opener(ProxyHandler({}))
    executable = sys.executable
    env = os.environ.copy()
    if sys.platform == "win32":
        # Run CPython directly with the venv launcher's environment. Popen then
        # owns the server itself and can stop it by handle without taskkill.
        executable = sys._base_executable
        env["__PYVENV_LAUNCHER__"] = sys.executable
    server = subprocess.Popen(
        [
            executable,
            "-m",
            "streamlit",
            "run",
            "app.py",
            "--server.headless=true",
            f"--server.address={host}",
            f"--server.port={port}",
            "--browser.gatherUsageStats=false",
            "--server.fileWatcherType=none",
        ],
        env=env,
        cwd=Path(__file__).resolve().parents[1],
    )
    try:
        deadline = time.monotonic() + 35
        while time.monotonic() < deadline:
            if server.poll() is not None:
                raise RuntimeError(f"Streamlit exited with {server.returncode}")
            try:
                with opener.open(url, timeout=1) as response:
                    if response.status == 200 and response.read().strip() == b"ok":
                        print("Illustrative simulation data |", url, "200 ok", flush=True)
                        break
            except (URLError, TimeoutError):
                pass
            time.sleep(0.25)
        else:
            raise TimeoutError(url)
    finally:
        if server.poll() is None:
            server.terminate()
            server.wait(timeout=8)
    with socket.socket() as sock:
        sock.settimeout(1)
        if sock.connect_ex((host, port)) == 0:
            raise RuntimeError("Test port still open")
    print(f"Stopped test server PID {server.pid}, port closed")


if __name__ == "__main__":
    main()
