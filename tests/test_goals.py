from test_runs import setup, launch, finish
from test_api import client
from lab.explore import Option, rank
from lab.goals import parse
from lab.models import Task

GOAL = "Find and open the Research Lab section of the KneeUp website."


def run(c, site, description, goal=None, **kw):
    data = setup(
        c,
        site,
        "/goal",
        steps=[],
        description=description,
        success={"kind": "text", "value": goal} if goal else None,
        exploration="autonomous",
        **kw,
    )
    return finish(c, launch(c, data)[0])


def test_false_positive_and_initial_information(tmp_path, site):
    with client(tmp_path, local=site) as c:
        for text in ("Research Lab", None):
            r = run(c, site, GOAL, text, language="zh-CN")
            first, last = r["steps"]
            assert not first["checks"]["success"]
            assert last["target"] == "Research Lab" and last["checks"]["activated"]
            assert last["dom"]["url"].endswith("/research") and last["screenshot"] == "2.jpg"
            assert r["status"] == "success" and last["candidates"][0]["relevance"] == 100
            assert "执行摘要" in c.get("/api/runs/" + r["id"] + "/study.html").text
        info = run(c, site, "Find office hours", "Office hours 10 AM")
        assert info["status"] == "success" and len(info["steps"]) == 1


def test_absent_and_cycle(tmp_path, site):
    with client(tmp_path, local=site) as c:
        for goal in ["Open Missing Studio", "Open Loop"]:
            r = run(c, site, goal)
            assert r["status"] in ("review", "failed") and len(r["steps"]) <= 4
            assert not any(s["action"] == "navigate" for s in r["steps"])
        wrong = run(
            c, site, GOAL, "Research Lab", requirements=[{"kind": "path", "value": "/wrong"}]
        )
        assert wrong["status"] != "success"


def test_strategy_changes_ranking():
    task = Task(
        project_id="p",
        title="Test",
        description=GOAL,
        exploration="autonomous",
        url="https://example.org",
        allowed_domain="example.org",
    )
    g = parse(task)
    assert g["entity"] == "Research Lab"
    a = Option(kind="navigate", target="Research Lab")

    def bonus(style, nav):
        return rank(
            a,
            dict(
                label=a.target,
                visible=a.target,
                href="/lab/",
                navigation=nav,
                inView=not nav,
                focus=False,
                semantic="a",
            ),
            g,
            dict(strategy=style),
        )[1]

    assert bonus("careful", True) > bonus("careful", False)
    assert bonus("quick", True) < bonus("quick", False)
