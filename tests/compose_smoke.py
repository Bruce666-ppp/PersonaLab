"""Run against a fresh, local --demo server. Requires only the Python standard library."""

import json
import time
from urllib.request import Request, ProxyHandler, build_opener

HOST = "http://127.0.0.1:8000"
TARGET = "http://127.0.0.1:8765"
client = build_opener(ProxyHandler({}))


def read(path, body=None):
    req = Request(
        HOST + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"X-PersonaLab": "1", "Content-Type": "application/json"},
    )
    with client.open(req, timeout=45) as response:
        return response.read()


def api(path, body=None):
    return json.loads(read("/api/" + path, body))


def smoke():
    health = api("health")
    assert health["status"] == "ready" and health["demo"] and health["loopback"] == TARGET
    assert not health["external"] and not health["ollama"]
    assert b"PersonaLab" in read("/")
    assert api("projects") == [], "Use a fresh test volume, never a personal workspace"
    person = next(p for p in api("personas") if p["name"] == "Digital Native")
    project = api("projects", {"name": "Northline container check", "url": TARGET})
    task = api(
        "tasks",
        {
            "project_id": project["id"],
            "title": "Search for Atlas",
            "url": TARGET,
            "allowed_domain": "127.0.0.1:8765",
            "test_data": True,
            "start": {"kind": "text", "value": "Find a trail"},
            "success": {"kind": "text", "value": "Atlas trail"},
            "steps": [
                {"kind": "fill", "target": "#query", "value": "Atlas"},
                {"kind": "click", "target": "Search"},
                {"kind": "click", "target": "Open Atlas"},
            ],
        },
    )
    job = api("runs", {"task_id": task["id"], "persona_ids": [person["id"]]})[0]
    path = "runs/" + job["id"]
    deadline = time.monotonic() + 75
    while True:
        job = api(path)
        assert time.monotonic() < deadline, "No terminal result"
        if job["status"] not in {"queued", "running", "cancelling"}:
            break
        time.sleep(0.3)
    assert job["status"] == "success", (job["status"], job["error"])
    assert job["calls_used"] == 0 and job["mode"] == "DETERMINISTIC"
    assert [s["action"] for s in job["steps"]] == ["visit", "fill", "click", "click"]
    assert job["steps"][-1]["checks"]["success"]
    assert read("/api/" + path + "/evidence/4.jpg").startswith(bytes([255, 216]))
    assert api(path + "/report.json")["metrics"]["success"]
    assert read("/api/" + path + "/report.html").count(b"data:image/jpeg;base64,") == 4
    assert read("/api/" + path + "/report.pdf").startswith(b"%PDF")
    print("PASS · Local Chromium journey, 4 steps and screenshots, 0 calls, JSON/HTML/PDF")


if __name__ == "__main__":
    smoke()
