import asyncio
from types import SimpleNamespace
import httpx2
import pytest
from lab.config import Config
from lab.models import Action
from lab.planners import Model
from lab.policy import Blocked
from lab.research import analysis, digest
from test_api import client
from test_runs import setup
from test_inference import scenario


@pytest.mark.parametrize(
    "response", ["", "{}", "invalid", "timeout", "429", '{"index":2,"basis":"goal"}']
)
def test_provider_halts_after_one(monkeypatch, response):
    run = scenario()
    planner = Model(Config(ollama="test", vision=False), run, None)

    async def answer(c, m):
        if response == "timeout":
            raise TimeoutError
        if response == "429":
            req = httpx2.Request("POST", "https://example.org")
            httpx2.Response(429, request=req).raise_for_status()
        return response

    monkeypatch.setattr(planner, "request", answer)
    with pytest.raises(Blocked) as exc:
        asyncio.run(planner.choose([Action(kind="inspect")], {"nodes": []}, None))
    assert run["calls_used"] == 1
    if response == "429":
        assert "429" in str(exc.value)


def test_diagnostics_and_guards(tmp_path, site, monkeypatch):
    async def tags(*args, **kw):
        return SimpleNamespace(
            raise_for_status=lambda: None, json=lambda: {"models": [{"name": "sample"}]}
        )

    async def show(self, url, **kw):
        assert url.endswith("/show")
        return SimpleNamespace(
            raise_for_status=lambda: None, json=lambda: {"capabilities": ["completion"]}
        )

    monkeypatch.setattr(httpx2.AsyncClient, "get", tags)
    monkeypatch.setattr(httpx2.AsyncClient, "post", show)
    with client(tmp_path, local=site, ollama="sample", vision=False) as c:
        obj = c.get("/api/providers").json()
        assert obj["online"] and not obj["validated"]
        assert obj["models"] == [dict(name="sample", vision=False, text=True)]
        data = {**setup(c, site), "mode": "LOCAL_AI"}
        assert c.post("/api/runs", json=data).status_code == 422
        c.app.state.queue.verified = "sample"
        assert c.post("/api/runs", json=data).status_code == 422
        assert (
            c.post(
                "/api/runs", json={**data, "authorized_calls": 6, "observation": "vision"}
            ).status_code
            == 422
        )


def test_pairs_and_versions():
    a = dict(
        id="a",
        task_id="t",
        task={},
        steps=[{"action": "click"}],
        metrics={},
        path=["a"],
        partial=True,
    )
    b = {**a, "id": "b", "steps": [], "path": ["a", "b"], "partial": False}
    x = analysis([a, b])
    assert x["partial_rate"] == 0.5 and x["success_rate"] is None
    assert x["pairs"][0]["action_distance"] == 1 and x["pairs"][0]["page_jaccard"] == 0.5
    assert digest(a) != digest(b)
