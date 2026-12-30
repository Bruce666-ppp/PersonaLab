from test_api import client
from lab import providers
from types import SimpleNamespace


def test_cloud_budget_and_forget(tmp_path, monkeypatch):
    async def fake(self, url, headers, json):
        assert url == "https://example.org/v1/chat/completions"
        assert json["max_tokens"] == 128
        return SimpleNamespace(
            raise_for_status=lambda: None,
            json=lambda: {"choices": [{"message": {"content": '{"index":0,"basis":"goal"}'}}]},
        )

    monkeypatch.setattr(providers.httpx.AsyncClient, "post", fake)
    monkeypatch.setattr(providers, "resolve", lambda *a: None)
    with client(tmp_path) as c:
        url = "/api/providers"
        assert c.put(url, json={"base": "http://localhost"}).status_code == 422
        opts = {
            "base": "https://example.org/v1",
            "key": "fictional-sample",
            "model": "demo",
            "budget": 1,
            "tokens": 128,
        }
        assert c.put(url, json=opts).json() == {"external": True}
        assert opts["key"] not in c.get("/api/health").text
        assert c.post(url + "/test/EXTERNAL_AI").status_code == 422
        c.app.state.queue.spend()
        import pytest

        with pytest.raises(providers.Blocked):
            c.app.state.queue.spend()
        assert c.post(url + "/test/EXTERNAL_AI").status_code == 422
        assert not c.delete(url).json()["external"]
        assert c.post(url + "/test/EXTERNAL_AI").status_code == 422
