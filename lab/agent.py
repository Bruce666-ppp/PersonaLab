import asyncio
from contextlib import suppress
from time import monotonic
from playwright.async_api import Error, TimeoutError as LocatorTimeout

from .browser import session
from . import goals
from .models import Action, Task
from .planners import Rules, Model
from .policy import Blocked
from .store import now


def task_from(data):
    return Task.model_validate({k: data[k] for k in Task.model_fields if k in data})


class Agent:
    """Bound every strategy and model to the same observe-plan-act-verify-record loop."""

    def __init__(self, cfg, run, save, spend):
        self.cfg, self.run, self.save = cfg, run, save
        self.task = task_from(run["task"])
        run["goal"] = goals.parse(self.task)
        self.executed = set()
        self.strategy = run["persona"]["strategy"]
        self.remaining = list(self.task.steps)
        self.planner = Rules() if run["mode"] == "DETERMINISTIC" else Model(cfg, run, spend)
        self.probe = {
            "keyboard": Action(kind="key", value="Tab"),
            "inspect": Action(kind="inspect"),
        }.get(self.strategy)
        self.retried = False
        self.observed = {}
        self.gate = asyncio.Event()
        self.gate.set()

    async def observe(self):
        return await self.browser.observe()

    async def plan(self, obs):
        if self.probe:
            action, self.probe = self.probe, None
            return action, "Persona strategy · " + self.strategy
        index, reason = await self.planner.choose(self.remaining, obs, self.browser)
        return self.remaining.pop(index), reason

    async def act(self, action):
        if self.strategy == "careful":
            await asyncio.sleep(0.6)
        if action is None:
            await self.browser.visit(self.task.url)
        else:
            await self.browser.act(action, self.task.test_data)

    async def verify(self, first):
        if first and self.task.start:
            self.observed["start"] = await self.browser.matches(self.task.start)
        if self.observed.get("start") is False:
            raise Blocked("Start condition unmet")
        if self.task.failure:
            self.observed["failure"] = await self.browser.matches(self.task.failure)
        if self.observed.get("failure"):
            raise Blocked("Failure condition observed")
        if self.task.milestone:
            self.observed["milestone"] = await self.browser.matches(self.task.milestone)
        self.observed["success"] = await goals.verify(self, first)
        return self.observed["success"]

    async def record(self, action, reason, obs, result, error, elapsed):
        step_id = len(self.run["steps"]) + 1
        shot = None
        capture_error = ""
        if obs and self.run["screenshots"]:
            try:
                shot = await self.browser.capture(step_id)
                after = await self.observe()
                if any(
                    after.get(k) != obs.get(k)
                    for k in ("url", "title", "hash", "scroll", "headings")
                ):
                    capture_error = "Page changed during capture. Treat image as unverified."
                if not shot:
                    capture_error = "Screenshot exceeded the 600 KB limit"
            except LocatorTimeout:
                capture_error = "Screenshot timed out after two attempts"
            except (Blocked, Error):
                capture_error = "Browser could not capture a stable in-scope image"
            except OSError:
                capture_error = "Screenshot could not be stored"
        self.run["steps"].append(
            {
                "id": step_id,
                "action": action.kind if action else "visit",
                "target": (action.target or action.value)
                if action
                else self.task.url.split("?")[0],
                "selection": action.value if action and action.kind == "select" else "",
                "reason": reason,
                "calls_used": self.run["calls_used"],
                "decision": self.run.pop("pending_decision", None),
                "usage": self.run.pop("pending_usage", None),
                "candidates": self.run.pop("ranking", []),
                "before_step": step_id - 1 if step_id > 1 else None,
                "replan": result == "ok" and not self.observed.get("success"),
                "timestamp": now(),
                "result": result,
                "checks": self.observed,
                "error": error,
                "screenshot": shot,
                "capture_error": capture_error,
                "source": "Playwright DOM" if obs else "Runner",
                "dom": obs,
                "elapsed_ms": round(elapsed * 1000),
            }
        )
        self.save()

    async def execute(self, folder):
        async with session(
            self.cfg,
            self.task,
            folder,
            self.run["screenshots"],
            self.run["trace"],
            self.task.language
            if self.task.exploration == "autonomous"
            else self.run["persona"]["language"],
        ) as self.browser:
            obs = None
            for i in range(self.task.max_steps):
                await self.gate.wait()
                self.observed = {}
                reason = "Open target"
                action = None
                t0 = monotonic()
                if i:
                    try:
                        action, reason = await self.plan(obs)
                    except Blocked as e:
                        await self.record(
                            Action(kind="inspect"),
                            "Planning stopped",
                            obs,
                            "failed",
                            str(e),
                            monotonic() - t0,
                        )
                        raise
                error = ""
                success = False
                result = "ok"
                obs = None
                try:
                    await self.gate.wait()
                    if action and action.kind not in self.task.allowed_actions:
                        raise Blocked("Action outside configured policy")
                    await self.act(action)
                    if action:
                        self.executed.add(action.kind)
                    stable = await self.browser.settle()
                    if not stable and action and action.kind in ("navigate", "click"):
                        stable = await self.browser.settle()
                    obs = self.current = await self.observe()
                    obs["stable"] = stable
                    success = await self.verify(i == 0)
                    if success:
                        result = "verified"
                    elif (
                        self.task.exploration == "guided" and not self.remaining and not self.probe
                    ):
                        # Permit asynchronous rendering without modifying the task.
                        for _ in range(4):
                            await asyncio.sleep(0.2)
                            stable = await self.browser.settle()
                            obs = self.current = await self.observe()
                            obs["stable"] = stable
                            if await self.verify(False):
                                success = True
                                result = "verified"
                                break
                        if not success:
                            raise Blocked("Success condition unmet")
                    if self.retried:
                        self.run["recoveries"] += 1
                        self.retried = False
                except asyncio.CancelledError:
                    await self.record(
                        action,
                        reason,
                        None,
                        "interrupted",
                        "Operation interrupted",
                        monotonic() - t0,
                    )
                    raise
                except LocatorTimeout:
                    if (
                        action
                        and action.kind in {"check", "wait", "click", "fill"}
                        and not self.retried
                        and self.strategy != "quick"
                        and i + 1 < self.task.max_steps
                    ):
                        # Retry observation only for clicks. A click might already have fired.
                        if (
                            action.kind == "click"
                            and await self.browser.locator(action.target).count()
                        ):
                            error = "Click did not settle"
                            result = "failed"
                        else:
                            self.remaining.insert(0, action)
                            error = "Target timed out. One retry scheduled"
                            self.retried = True
                            result = "retry"
                    else:
                        error = "Page or locator timeout"
                        result = "timeout"
                except Blocked as e:
                    error = str(e)
                    result = "failed"
                except Error:
                    error = (
                        self.browser.gate.error or "Browser action failed or target was ambiguous"
                    )
                    result = "failed"
                if not obs:
                    with suppress(Error, Blocked):
                        obs = await self.observe()
                await self.record(action, reason, obs, result, error, monotonic() - t0)
                if result == "timeout":
                    raise TimeoutError(error)
                if result == "failed":
                    raise Blocked(error)
                if success:
                    return
                if action and action.kind in ("finish", "blocker"):
                    break
            if not self.task.success and not self.task.requirements:
                self.run["review_required"] = True
                return
            raise Blocked("Step limit reached")
