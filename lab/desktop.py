"""Windows workstation manager. Only the matching local instance can shut itself down."""

import json
import os
import secrets
import socket
import sys
import time
import subprocess
import webbrowser
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler

home = "http://127.0.0.1:8000"
root = Path(".lab")
state = root / "desktop.json"


def rpc(action, secret=""):
    req = Request(
        home + "/api/desktop/" + action,
        data=b"" if secret else None,
        headers={"X-PersonaLab": "1", "X-Stop": secret},
    )
    return json.load(build_opener(ProxyHandler({})).open(req, timeout=1))


def matches(data):
    try:
        return data.get("instance") and rpc("identity")["instance"] == data["instance"]
    except (OSError, ValueError, KeyError):
        return False


def launch(action):
    root.mkdir(exist_ok=True)
    data = json.loads(state.read_text()) if state.exists() else {}
    if action == "stop":
        if not matches(data):
            print("No matching PersonaLab process. Nothing stopped.")
            return
        rpc("stop", data["secret"])
        for _ in range(100):
            if not matches(data):
                print("PersonaLab stopped.")
                return
            time.sleep(0.15)
        raise SystemExit("Graceful shutdown pending. No process was killed.")
    if not matches(data):
        for port in (8000, 8765):
            with socket.socket() as sock:
                try:
                    sock.bind(("127.0.0.1", port))
                except OSError:
                    raise SystemExit(
                        f"Port {port} already in use. Close the conflicting service manually."
                    )
        if not Path("web/dist/index.html").exists():
            raise SystemExit("Missing frontend build.")
        from playwright.sync_api import sync_playwright

        with sync_playwright():
            if not list(
                Path(os.environ["PLAYWRIGHT_BROWSERS_PATH"]).glob(
                    "chromium_headless_shell-*/**/chrome-headless-shell.exe"
                )
            ):
                raise SystemExit("Missing Chromium headless shell.")
        data = {"instance": secrets.token_hex(12), "secret": secrets.token_hex(32)}
        with (root / "desktop.log").open("ab") as log:
            job = subprocess.Popen(
                [sys.executable, "-m", "lab", "--demo"],
                env={
                    **os.environ,
                    "LAB_CONTAINER": "0",
                    "LAB_DATA": str(root),
                    "LAB_INSTANCE": data["instance"],
                    "LAB_STOP": data["secret"],
                },
                stdout=log,
                stderr=log,
                stdin=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
        for _ in range(100):
            if matches(data):
                break
            if job.poll() is not None:
                raise SystemExit("Startup failed. Inspect .lab/desktop.log")
            time.sleep(0.25)
        else:
            raise SystemExit("Startup timed out. Inspect .lab/desktop.log")
        state.write_text(json.dumps(data))
    print("PersonaLab ready", home)
    if not os.getenv("LAB_NO_OPEN"):
        webbrowser.open(home)


if __name__ == "__main__":
    launch(sys.argv[1])
