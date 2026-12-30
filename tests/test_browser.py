import asyncio
from types import SimpleNamespace

from lab.browser import session
from lab.config import Config
from lab.models import Action, Condition
from lab.policy import Blocked
import pytest
from playwright.async_api import TimeoutError as CaptureTimeout, Page


def test_browser(site, tmp_path):
    async def run():
        async with session(
            Config(root=tmp_path, local=site), SimpleNamespace(url=site), tmp_path, trace=True
        ) as b:
            await b.visit(site)
            assert "Find a trail" in (await b.observe())["text"]
            await b.act(Action(kind="key", value="Tab"))
            await b.act(Action(kind="scroll"))
            await b.act(Action(kind="fill", target="#query", value="Atlas"), True)
            await b.act(Action(kind="click", target="Search"))
            await b.act(Action(kind="click", target="#trail"))
            await b.act(Action(kind="wait", target="/atlas"))
            assert await b.matches(Condition(kind="text", value="Atlas trail"))
            assert (tmp_path / await b.capture(1)).read_bytes().startswith(bytes([255, 216]))
            with pytest.raises(Blocked):
                await b.act(Action(kind="key", value="Atlas"))
            with pytest.raises(Blocked, match="redirect"):
                await b.visit(site + "/redirect")
        assert (tmp_path / "trace.zip").stat().st_size > 200

    asyncio.run(run())


def test_capture_timeout_retries_only_the_image(site, tmp_path, monkeypatch):
    capture = Page.screenshot
    attempts = []

    async def delayed(self, **kwargs):
        attempts.append(kwargs)
        if len(attempts) == 1:
            raise CaptureTimeout("cold start")
        return await capture(self, **kwargs)

    monkeypatch.setattr(Page, "screenshot", delayed)

    async def run():
        async with session(Config(local=site), SimpleNamespace(url=site), tmp_path) as browser:
            await browser.visit(site)
            filename = await browser.capture(1)
            assert (tmp_path / filename).read_bytes().startswith(bytes([255, 216]))
            assert len(attempts) == 2 and all(a["mask"] for a in attempts)

    asyncio.run(run())
