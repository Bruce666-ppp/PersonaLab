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
