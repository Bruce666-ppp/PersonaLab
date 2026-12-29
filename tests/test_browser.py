import asyncio
from types import SimpleNamespace

from lab.browser import session
from lab.config import Config
from lab.models import Action, Condition
from lab.policy import Blocked
import pytest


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
