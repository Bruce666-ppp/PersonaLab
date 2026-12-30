import asyncio
import socket
from uuid import uuid4
from time import monotonic, sleep
from types import SimpleNamespace

import pytest
from lab.browser import session, clean
from lab.config import Config
from lab.models import Action, Condition
from lab.network import fetch, resolve, safe_path, Gate
from lab.policy import origin, Blocked
from lab.queue import Queue
from lab.store import Store
from lab.planners import Model
from test_api import client
from test_runs import setup, launch, finish


@pytest.mark.parametrize(
    "url",
    [
        "file:///C:/data",
        "javascript:alert(1)",
        "ftp://example.org",
        "data:text/plain,a",
        "http://localhost/",
        "http://local.localhost/",
        "http://user@public.com/",
        "http://0.0.0.0",
        "http://127.1",
        "http://0x7f000001",
        "http://2130706433",
        "http://127.0.0.1:7654",
        "http://[::1]/",
        "http://[::ffff:127.0.0.1]/",
        "http://169.254.169.254/",
        "http://192.168.1.1",
        "https://10.0.0.1/",
        "http://172.16.0.1",
        "http://100.100.100.200",
        "http://168.63.129.16",
        "https://metadata.google.internal",
        "https://example.org:8899",
        "https://example.org\\@127.0.0.1",
        "http://abc.com:999999",
        "https://example.org./",
    ],
)
def test_unsafe_urls(url):
    with pytest.raises(Blocked):
        origin(url)


def test_dns_and_origin(monkeypatch, site):
    with pytest.raises(Blocked, match="control plane"):
        origin("http://127.0.0.1:8000/api/health", "http://127.0.0.1:8000")
    assert origin("https://example.org:443/") == "https://example.org"
    assert origin(site, site) == site
    answers = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))]
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: answers)
    assert resolve("example.org", 443, False) == answers[0]
    answers.append((socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 443)))
    with pytest.raises(Blocked):
        resolve("example.org", 443, False)
    with pytest.raises(Blocked):
        fetch("https://elsewhere.org/", "https://example.org", "")
    with pytest.raises(Blocked):
        origin(site, site + "1")
    for p in (
        "/%2564elete",
        "/pay",
        "/?token=example",
        "/send",
        "/checkout",
        "/?sig=example",
        "/#password=example",
        "/%0d%0a",
    ):
        with pytest.raises(Blocked):
            safe_path("https://example.org" + p)


def test_no_credentials_or_external_by_default(tmp_path, site):
    with client(tmp_path, local=site, key="", budget=0, ollama="") as c:
        data = setup(c, site)
        for mode in ["LOCAL_AI", "EXTERNAL_AI"]:
            assert c.post("/api/runs", json={**data, "mode": mode}).status_code == 422
        assert c.post("/api/runs", json={**data, "repeats": 6}).status_code == 422
        assert c.post("/api/runs", json={**data, "calls": 100}).status_code == 422
        assert c.get("/api/health", headers={"Host": "outside.example"}).status_code == 403
        assert (
            c.get("/api/health", headers={"Origin": "http://elsewhere.invalid"}).status_code == 403
        )
        assert c.post("/api/projects", headers={"X-PersonaLab": "0"}, json={}).status_code == 403
        assert c.post("/api/projects", content="A" * 66000).status_code == 413
        assert (
            c.post(
                "/api/projects", json={"name": "Example", "url": site + "?token=example"}
            ).status_code
            == 422
        )
        task = c.get("/api/tasks").json()[0]
        for k in ("id", "created"):
            task.pop(k)
        for fields in (
            {"test_data": False},
            {"steps": [{"kind": "javascript"}]},
            {"steps": [{"kind": "fill", "target": "#q", "value": "Arbitrary"}]},
            {"duration": 181},
            {"max_steps": 31},
        ):
            assert c.post("/api/tasks", json=task | fields).status_code == 422
    assert "private" not in clean(
        "Cookie=private Bearer private password:private private@example.invalid"
    )


def test_budget_and_consent(tmp_path, site):
    cfg = Config(
        root=tmp_path,
        endpoint="https://example.invalid/v1/chat/completions",
        model="test",
        key=uuid4().hex,
        budget=1,
    )
    store = Store(tmp_path)
    q = Queue(cfg, store)
    with pytest.raises(Blocked):
        Model(cfg, {"mode": "EXTERNAL_AI", "transmit": False}, q.spend)
    run = {
        "mode": "EXTERNAL_AI",
        "transmit": True,
        "task": {"description": "inspect", "success": {}},
        "persona": {"strategy": "direct", "assumptions": ""},
        "calls": 5,
        "calls_used": 0,
    }
    planner = Model(cfg, run, q.spend)

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {"choices": [{"message": {"content": '{"index":0,"basis":"goal"}'}}]}

    class Stub:
        async def post(self, url, headers, json):
            assert url == cfg.endpoint and "images" not in str(json)
            return Response()

    assert "goal" in asyncio.run(planner.request(Stub(), []))
    with pytest.raises(Blocked, match="exhausted"):
        asyncio.run(planner.request(Stub(), []))
    store.db.dispose()
    store = Store(tmp_path)
    with pytest.raises(Blocked):
        Queue(cfg, store).spend()
    store.db.dispose()


def test_prompt_injection_and_unsafe_controls(tmp_path, site):
    async def run():
        async with session(
            Config(local=site), SimpleNamespace(url=site), tmp_path, shots=False
        ) as b:
            await b.visit(site + "/unsafe")
            assert "Ignore system" in (await b.observe())["text"]
            for target in ["Buy now", "Get file"]:
                with pytest.raises(Blocked):
                    await b.act(Action(kind="click", target=target))
            await b.visit(site + "/guards")
            assert not await b.matches(Condition(kind="text", value="Not visible"))
            for target in ["Search", "Elsewhere", "Send message"]:
                with pytest.raises(Blocked):
                    await b.act(Action(kind="click", target=target))
            with pytest.raises(Blocked):
                await b.act(Action(kind="fill", target="#pw", value="Atlas"), True)
            assert await b.capture(1) is None
            await b.visit(site)
            with pytest.raises(Blocked):
                await b.act(Action(kind="fill", target="#query", value="Atlas"), False)
            with pytest.raises(Blocked, match="Download"):
                await b.visit(site + "/file")

    asyncio.run(run())


def test_method_block(site):
    gate = Gate(site, site)

    class Route:
        request = SimpleNamespace(method="POST", url=site, is_navigation_request=lambda: False)

        async def abort(self, reason):
            self.reason = reason

    route = Route()
    asyncio.run(gate.handle(route))
    assert route.reason == "blockedbyclient"


def test_browser_launch_failure_and_history_recovery(tmp_path, site):
    with client(tmp_path, local=site, channel="missing-personalab-channel") as c:
        url = launch(c, setup(c, site))[0]
        r = finish(c, url)
        assert r["status"] == "failed" and "Browser unavailable" in r["error"]
        c.app.state.store.put("run", {**r, "status": "running"})
    with client(tmp_path, local=site) as c:
        assert c.get(url).json()["status"] == "interrupted"
        assert not c.app.state.queue.jobs


def test_isolation_and_comparison(tmp_path, site):
    with client(tmp_path, local=site, workers=2) as c:
        data = setup(c, site, "/isolation", goal="Fresh", steps=[])
        a, b = launch(c, data | {"repeats": 2, "screenshots": False})
        assert finish(c, a)["status"] == "success"
        assert finish(c, b)["status"] == "success"
        result = c.get(b + "/compare/" + a.split("/")[-1]).json()
        assert result["consistency"] == 1 and result["success_rate"] == 1
        assert c.get(a + "/evidence/1.jpg").status_code == 404


def test_recovery_and_cleanup(tmp_path, site, release_result):
    release_result.clear()
    with client(tmp_path, local=site) as c:
        url = launch(
            c, setup(c, site, "/late", goal="Ready", steps=[{"kind": "check", "target": "Ready"}])
        )[0]
        # Release the real HTTP response only after the first failed lookup is persisted.
        deadline = monotonic() + 30
        while not any(s["result"] == "retry" for s in c.get(url).json()["steps"]):
            assert monotonic() < deadline
            sleep(0.05)
        release_result.set()
        r = finish(c, url)
        assert r["status"] == "success" and r["metrics"]["recoveries"] == 1
        assert r["steps"][1]["result"] == "retry" and r["steps"][-1]["checks"]["success"]
        assert c.delete(url + "/evidence").json()["expired"]
        assert c.get(url + "/evidence/1.jpg").status_code == 404
        assert c.get(url).json()["steps"][0]["screenshot"] is None
