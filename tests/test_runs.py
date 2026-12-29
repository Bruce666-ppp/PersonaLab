from time import monotonic, sleep

from test_api import client
from lab.evaluation import ACTIVE


def setup(c, site, path="", goal="Atlas trail", steps=None, **opts):
    p = c.post("/api/projects", json={"name": "Trail", "url": site}).json()
    task = {
        "project_id": p["id"],
        "title": "Find Atlas",
        "url": site + path,
        "allowed_domain": site.split("//")[1],
        "success": {"kind": "text", "value": goal},
        "test_data": True,
        "steps": steps
        if steps is not None
        else [
            {"kind": "fill", "target": "#query", "value": "Atlas"},
            {"kind": "click", "target": "Search"},
            {"kind": "click", "target": "Open Atlas"},
        ],
        **opts,
    }
    response = c.post("/api/tasks", json=task)
    assert response.status_code == 201, response.text
    return {
        "task_id": response.json()["id"],
        "persona_ids": [c.get("/api/personas").json()[1]["id"]],
    }


def launch(c, payload):
    r = c.post("/api/runs", json=payload)
    assert r.status_code == 202, r.text
    return ["/api/runs/" + row["id"] for row in r.json()]


def finish(c, url):
    deadline = monotonic() + 55
    while monotonic() < deadline:
        run = c.get(url).json()
        if run["status"] not in ACTIVE:
            return run
        sleep(0.15)
    raise AssertionError(run["status"])


def test_multi_reports_restart(tmp_path, site):
    with client(tmp_path, local=site, workers=2) as c:
        data = setup(c, site)
        data["persona_ids"].append(c.get("/api/personas").json()[-1]["id"])
        urls = launch(c, data)
        a, b = [finish(c, url) for url in urls]
        assert a["status"] == b["status"] == "success", (a["error"], b["error"])
        assert a["metrics"]["steps"] == 4 and b["metrics"]["steps"] == 5
        assert (
            a["metrics"]["accessibility_warnings"] > 0 and a["metrics"]["navigation_changes"] == 1
        )
        assert c.get(urls[0] + "/evidence/1.jpg").content[:2] == bytes([255, 216])
        assert c.get(urls[0] + "/report.json").json() == a
        assert "data:image/jpeg;base64" in c.get(urls[0] + "/report.html").text
        assert c.get(urls[0] + "/report.pdf").content.startswith(b"%PDF")
        comparison = c.get(urls[1] + "/compare/" + a["id"]).json()
        assert comparison["delta"]["steps"] == 1 and comparison["evidence_changed"]
    with client(tmp_path, local=site) as c:
        assert len(c.get("/api/runs").json()) == 2
        assert c.get(urls[0]).json() == a


def test_failure_timeout_cancel(tmp_path, site):
    with client(tmp_path, local=site, workers=1) as c:
        payload = setup(c, site, "/slow", steps=[], duration=2)
        urls = launch(c, {**payload, "repeats": 3})
        assert sum(r["status"] == "running" for r in c.get("/api/runs").json()) == 1
        assert c.post(urls[2] + "/cancel").json()["status"] == "cancelled"
        sleep(0.4)
        c.post(urls[0] + "/cancel")
        assert finish(c, urls[0])["status"] == "cancelled"
        assert finish(c, urls[1])["status"] == "timeout"
        url = launch(c, setup(c, site, steps=[]))[0]
        bad = finish(c, url)
        assert bad["status"] == "failed" and bad["error"] == "Success condition unmet"
        assert bad["issues"][-1]["level"] == "Hypothesis"


def test_start_and_failure_override_matching_success(tmp_path, site):
    with client(tmp_path, local=site) as c:
        present = {"kind": "text", "value": "Find a trail"}
        missing = {"kind": "visible", "value": "#does-not-exist"}
        for checks, message in [
            ({"start": missing}, "Start condition unmet"),
            ({"start": present, "failure": present}, "Failure condition observed"),
        ]:
            data = setup(c, site, goal=present["value"], steps=[], **checks)
            attempt = finish(c, launch(c, data)[0])
            assert attempt["status"] == "failed" and attempt["error"] == message
            assert attempt["steps"][0]["result"] == "failed"
            assert attempt["steps"][0]["screenshot"] == "1.jpg"
