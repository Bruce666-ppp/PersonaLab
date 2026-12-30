from test_api import client
from test_runs import setup, launch, finish
from time import sleep


def test_live_discovery_pause_and_resume(tmp_path, site):
    with client(tmp_path, local=site) as c:
        data = setup(
            c, site, steps=[], exploration="autonomous", description="Find the Atlas trail"
        )
        url = launch(c, data)[0]
        assert c.post(url + "/pause").json()["status"] == "paused"
        sleep(0.35)
        assert c.get(url).json()["status"] == "paused"
        assert c.post(url + "/resume").json()["status"] == "running"
        r = finish(c, url)
        assert r["status"] == "success", (r["error"], [x["target"] for x in r["steps"]])
        assert [s["action"] for s in r["steps"]] == ["visit", "fill", "click", "navigate"]
        assert all(s["screenshot"] for s in r["steps"])
        assert c.get(url + "/study.json").json()["runs"] == [r]
        assert "data:image/jpeg" in c.get(url + "/study.html").text
        assert "Persona" in c.get(url + "/study.csv").text
        assert c.get(url + "/study.pdf").content.startswith(b"%PDF")


def test_unverified_dangerous_page(tmp_path, site):
    with client(tmp_path, local=site) as c:
        data = setup(
            c,
            site,
            "/unsafe",
            steps=[],
            success=None,
            exploration="autonomous",
            description="Find art",
        )
        r = finish(c, launch(c, data)[0])
        assert r["status"] == "review" and not r["metrics"]["success"]
        assert not any(s["action"] in ("click", "navigate", "fill") for s in r["steps"])
        assert len(r["steps"]) < r["task"]["max_steps"]


def test_mock_model_chooses_new_controls(tmp_path, site, monkeypatch):
    import json
    from lab.planners import Model

    observed = []

    async def decide(self, client, messages):
        data = json.loads(messages[-1]["content"])
        options = data["allowed"]
        wanted = ["fill", "click", "navigate"][len(observed)]
        observed.append(options)
        return json.dumps(
            {
                "index": next(i for i, a in enumerate(options) if a["kind"] == wanted),
                "basis": "goal",
                "feedback": {
                    "expected": "Trail",
                    "noticed": "Control",
                    "confused": "",
                    "choice": "Search",
                    "blocker": "",
                },
            }
        )

    monkeypatch.setattr(Model, "request", decide)
    with client(tmp_path, local=site, ollama="fixture", vision=False, mock_transport=True) as c:
        data = setup(
            c, site, steps=[], exploration="autonomous", description="Find the Atlas trail"
        )
        c.app.state.queue.verified = "fixture"
        r = finish(c, launch(c, {**data, "mode": "LOCAL_AI", "authorized_calls": 6})[0])
        assert r["status"] == "success" and len(r["feedback"]) == 3
        assert r["source"] == "Real browser + Mock Provider"
        assert "Open Atlas" not in str(observed[0]) and "Open Atlas" in str(observed[-1])
