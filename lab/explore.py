"""Generate an ephemeral action menu from the live document at every decision."""

import asyncio
import re
from typing import Literal
from playwright.async_api import Error
from .agent import Agent
from .goals import relevance
from .browser import clean, NAVIGATION
from .models import Input, Action
from .network import RISK, safe_path
from .policy import Blocked, origin


class Option(Input):
    kind: Literal[
        "click", "navigate", "fill", "select", "key", "scroll", "back", "wait", "finish", "blocker"
    ]
    target: str = ""
    value: str = ""


ELEMENTS = "a[href],button,input[type=search],input[type=text],select"
DESCRIBE = """e=>({
 visible:(e.innerText||"").trim().slice(0,120),semantic:e.getAttribute("role")||e.localName,
 inView:e.getBoundingClientRect().top>=0&&e.getBoundingClientRect().top<innerHeight,
 navigation:!!e.closest("nav,header,[role=navigation]"),
 tag:e.localName,label:(e.getAttribute('aria-label')||e.labels?.[0]?.innerText||e.innerText||e.placeholder||e.title||'').trim().slice(0,120),
 href:e.href||'', unsafe:!!(e.disabled||e.target||e.hasAttribute('download')||e.closest('[contenteditable]')||(e.form&&e.type!=='button'&&e.localName!=='input')),
 filled:!!e.value,
 choices:e.localName==='select'?[...e.options].filter(o=>!o.disabled&&!o.selected).slice(0,12).map(o=>o.label.slice(0,80)):[],
 focus:document.activeElement===e
})"""


def score(item, goal, person, focused):
    label = (item.target + " " + item.value).lower()
    tokens = set(re.findall(r"[a-z0-9]{2,}|[\u3400-\u9fff]", goal.lower())) - set(
        "the and find for with from open related understand its within".split()
    )
    synonyms = {
        "明天": "tomorrow",
        "今天": "today",
        "下午": "afternoon",
        "藝術": "art",
        "艺术": "art",
        "設計": "design",
        "设计": "design",
        "探索": "explore",
        "活動": "activity",
        "活動類型": "category",
        "研究": "research",
        "專案": "project",
        "展覽": "exhibition",
        "音樂": "music",
    }
    value = sum(6 for word in tokens if word in label)
    value += sum(9 for k, v in synonyms.items() if k in label and v in tokens)
    if item.kind == "select" and not value:
        value -= 10
    if item.kind == "fill":
        value += 14
    if re.search(r"\bsearch\b|搜索|搜尋", label):
        value += 5
    if re.search(r"explore|project|research|menu|导航|專案", label):
        value += 2
    style = person["strategy"]
    if style == "careful":
        value += 3 if len(label.split()) in (2, 3, 4) else -1
    if style == "keyboard":
        value += 10 if focused else 0
    if style == "quick" and item.kind == "navigate":
        value += 3
    if style == "inspect" and re.search(
        r"details|research|technical|about|documentation|info", label
    ):
        value += 6
    if person.get("interaction") == "Keyboard" and focused:
        value += 5
    if person.get("exploration") == "Plain labels" and re.search(r"[A-Z]{3,}", item.target):
        value -= 5
    if person.get("pressure") == "High" and item.kind == "navigate":
        value += 2
    return value


def rank(item, info, goal, person):
    relevance_score = relevance(goal["entity"], info)
    style = person["strategy"]
    bonus = {
        "careful": (9 if info["visible"] else -14) + 8 * info["navigation"],
        "direct": 6 * (item.kind in ("navigate", "fill")),
        "quick": 10 * info["inView"] + 6 * (item.kind == "navigate"),
        "keyboard": 12 * info["focus"] + 8 * (info["semantic"] in ("a", "button", "link")),
        "inspect": 10 * (not info["navigation"] and bool(relevance_score)),
    }[style]
    return relevance_score, bonus


class Explorer(Agent):
    async def menu(self):
        page = self.browser.page
        self.browser.check_scope()
        options = []
        for node in (await page.locator(ELEMENTS).element_handles())[:80]:
            try:
                if not await node.is_visible():
                    continue
                info = await node.evaluate(DESCRIBE)
                label = clean(info["label"])
                if not label or info["unsafe"] or RISK.search(label):
                    continue
                tag = info["tag"]
                if tag == "a":
                    if origin(info["href"], self.cfg.local) != self.browser.gate.allowed:
                        continue
                    safe_path(info["href"])
                    candidates = [Option(kind="navigate", target=label)]
                elif tag == "input":
                    if not self.task.test_data or info["filled"]:
                        continue
                    candidates = [Option(kind="fill", target=label, value="Atlas")]
                elif tag == "select":
                    candidates = [
                        Option(kind="select", target=label, value=x)
                        for x in info["choices"]
                        if x and not RISK.search(x) and clean(x) == x
                    ]
                elif re.search(
                    NAVIGATION,
                    label,
                    re.I,
                ):
                    candidates = [Option(kind="click", target=label)]
                else:
                    continue
                for item in candidates:
                    rel, bonus = rank(item, info, self.run["goal"], self.run["persona"])
                    base = score(item, self.task.description, self.run["persona"], info["focus"])
                    info = {**info, "rel": rel, "bonus": bonus}
                    options.append(
                        (
                            rel + bonus + base + int(info["inView"]),
                            item,
                            node,
                            info,
                        )
                    )
            except (Error, Blocked):
                continue
        return sorted(options, key=lambda x: -x[0])

    async def plan(self, obs):
        self.selected = None
        if self.probe:
            return await super().plan(obs)
        state = (obs["url"], obs["text"], obs["scroll"], obs["focus"])
        if not hasattr(self, "attempts"):
            self.attempts = set()
        options = await self.menu()
        self.run["ranking"] = [
            dict(
                label=o[1].target,
                action=o[1].kind,
                score=o[0],
                relevance=o[3]["rel"],
                strategy_bonus=o[3]["bonus"],
                in_view=o[3]["inView"],
                role=clean(o[3]["semantic"][:40]),
            )
            for o in options[:16]
        ]
        if self.run["mode"] == "DETERMINISTIC":
            if self.run["goal"]["intent"] == "navigation":
                options = [
                    o
                    for o in options
                    if o[3]["rel"]
                    or (
                        self.task.test_data
                        and (
                            o[1].kind == "fill" or re.search(r"\bsearch\b|搜索", o[1].target, re.I)
                        )
                    )
                    or re.fullmatch("menu|菜单|選單", o[1].target, re.I)
                ]
            visited = {s["dom"]["url"] for s in self.run["steps"] if s.get("dom")}
            options = [
                o
                for o in options
                if o[0] >= 0
                and o[3]["href"] not in visited
                and not any(
                    s["target"] == o[1].target and s["action"] == o[1].kind
                    for s in self.run["steps"]
                )
            ]
        extras = [
            Option(kind="scroll"),
            Option(kind="wait"),
            Option(kind="key", value="Tab"),
            Option(kind="key", value="Escape"),
            Option(kind="finish"),
            Option(kind="blocker"),
        ]
        if any(s["action"] == "navigate" for s in self.run["steps"]):
            extras.append(Option(kind="back"))
        options = [
            o
            for o in options
            if (state, o[1].model_dump_json()) not in self.attempts
            and sum(
                s["target"] == o[1].target and s["action"] == o[1].kind for s in self.run["steps"]
            )
            < 2
        ][:16]
        if self.run["mode"] == "DETERMINISTIC":
            if obs["dialog"]:
                extras.insert(0, extras[3])
            if self.strategy == "quick" or (
                not options
                and self.run["goal"]["intent"] == "navigation"
                and len(self.run["steps"]) >= 3
            ):
                extras = [Option(kind="blocker")]
            extras = [
                a
                for a in extras
                if a.kind not in ("key", "finish") or (obs["dialog"] and a.value == "Escape")
            ]
        options.extend(
            (0, a, None, None) for a in extras if (state, a.model_dump_json()) not in self.attempts
        )
        options = [o for o in options if o[1].kind in self.task.allowed_actions]
        if not options:
            raise Blocked("Repeated state without a new action")
        idx, reason = await self.planner.choose([x[1] for x in options], obs, self.browser)
        _, item, node, info = options[idx]
        self.attempts.add((state, item.model_dump_json()))
        self.selected = node, info
        if self.run["mode"] == "DETERMINISTIC":
            reason = (
                f"{self.strategy} · {item.target} · score {options[idx][0]} · relevance {info['rel']} · strategy {info['bonus']}"
                if node
                else "No new matching control"
            )
        return item, reason

    async def act(self, action):
        if not isinstance(action, Option):
            return await super().act(action)
        if self.strategy == "careful":
            await asyncio.sleep(0.6)
        page = self.browser.page
        self.browser.check_scope()
        node, info = self.selected
        if node:
            try:
                if not await node.is_visible() or await node.evaluate(DESCRIBE) != {
                    k: v for k, v in info.items() if k not in ("rel", "bonus")
                }:
                    raise Error("Changed")
            except Error:
                matches = [
                    o for o in await self.menu() if o[1] == action and o[3]["href"] == info["href"]
                ]
                if len(matches) != 1:
                    raise Blocked("Control changed before action")
                node = matches[0][2]
                self.run["recoveries"] += 1
            await self.browser.act(action, self.task.test_data, node)
        elif action.kind == "back":
            await page.go_back(wait_until="domcontentloaded")
        elif action.kind == "wait":
            await asyncio.sleep(0.65)
        elif action.kind in ("key", "scroll"):
            await self.browser.act(Action(kind=action.kind, value=action.value))
        elif self.task.success:
            raise Blocked("Exploration ended without the required evidence")
        self.browser.check_scope()
