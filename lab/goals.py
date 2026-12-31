"""Conservative template parsing and independently observed destination checks."""

import re
from urllib.parse import urlsplit

NAV = r"\b(?:open|visit|navigate(?: to)?|go to|enter|click(?: on)?|reach|access|follow)\b|打开|打開|进入|進入|跳转到|前往|点击|點擊"
ALIASES = {
    "科研实验室": "research lab",
    "研究实验室": "research lab",
    "研究實驗室": "research lab",
    "research laboratory": "research lab",
    "联系我们": "contact",
    "关于我们": "about",
}


def norm(s):
    s = " ".join(re.findall(r"\w+", s.casefold().replace("_", " ")))
    for k, v in ALIASES.items():
        s = s.replace(k, v)
    return s


def parse(t):
    text = t.description or t.title
    nav = re.search(NAV, text, re.I)
    intent = t.intent
    if intent == "auto":
        intent = (
            "navigation"
            if nav
            else "compare"
            if re.search("compare|比较|對比", text, re.I)
            else "search"
            if re.search(r"\bsearch\b|搜索|搜尋", text, re.I)
            else "information"
        )
    if nav:
        intent = "navigation"
    raw = (
        text[nav.end() :]
        if nav
        else re.sub(r"^(?:find|search for|locate|compare|查找|寻找)\s*", "", text, flags=re.I)
    )
    raw = re.sub(r"^\s*(?:the |a |an )", "", raw, flags=re.I)
    raw = re.split(
        r"\s+(?:section|page|on the|of the|from the|and then)\b|页面|頁面|栏目|部分",
        raw,
        flags=re.I,
    )[0]
    entity = t.entity or raw.strip(' .“”"。')[:120]
    return dict(
        intent=intent,
        entity=entity,
        aliases=[norm(entity), "explore " + norm(entity)],
        start=t.url.split("?")[0],
        expected="activation + destination evidence"
        if intent == "navigation"
        else "observable conditions",
        limits=[t.max_steps, t.duration],
        prohibited="writes, downloads, credentials, cross-origin",
        requires=[c.model_dump() for c in [t.success, *t.requirements] if c],
    )


def relevance(entity, info):
    q = norm(entity)
    labels = [norm(info[k]) for k in ("label", "visible")]
    path = norm(urlsplit(info["href"]).path)
    if not q:
        return 0
    if q in labels:
        return 100
    if any(" " + q + " " in " " + s + " " for s in labels):
        return 82
    if " " + q + " " in " " + path + " ":
        return 64
    tokens = set(q.split())
    overlap = max(len(tokens.intersection(s.split())) for s in labels)
    return 42 if overlap and overlap / len(tokens) > 0.5 else 0


async def verify(agent, first):
    t = agent.task
    g = agent.run["goal"]
    now = agent.current
    if first:
        agent.initial = now
    initial = agent.initial
    facts = agent.observed
    nav = g["intent"] == "navigation"
    conditions = [c for c in [t.success, *t.requirements] if c]
    for c in conditions:
        if c.kind == "hash":
            ok = now["hash"] == c.value.lstrip("#")
        elif c.kind == "region":
            ok = (
                await agent.browser.locator(c.value).first.evaluate(
                    "e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&r.top<innerHeight&&r.bottom>0&&getComputedStyle(e).visibility==='visible'}"
                )
                if await agent.browser.locator(c.value).count()
                else False
            )
        elif c.kind == "action":
            ok = c.value in agent.executed
        elif c.kind == "changed":
            ok = any(now[k] != initial[k] for k in ("url", "hash", "title", "text"))
        else:
            ok = await agent.browser.matches(c)
        facts[c.kind + " · " + c.value] = ok
    matched = all(facts[c.kind + " · " + c.value] for c in conditions)
    if first:
        agent.initial_checks = facts.copy()
    if nav:
        route = now["url"] != initial["url"]
        fragment = bool(now["hash"] and now["hash"] != initial["hash"])
        entity = norm(g["entity"])
        title = now["title"] != initial["title"] and entity in norm(now["title"])
        heading = any(entity in norm(h) and h not in initial["headings"] for h in now["headings"])
        section = now["sections"] != initial["sections"] and any(
            entity in norm(h) and h not in initial["sections"] for h in now["sections"]
        )
        explicit = any(
            (
                c.kind in ("region", "path", "hash", "visible", "title")
                or (route and c.kind == "text")
            )
            and not agent.initial_checks[c.kind + " · " + c.value]
            and facts[c.kind + " · " + c.value]
            for c in conditions
        )
        activated = bool(agent.executed.intersection({"click", "navigate"}))
        facts.update(
            activated=activated,
            transition=route or fragment or heading or section or explicit,
            destination=bool(explicit or (entity and (title or heading or section))),
            stable=now["stable"],
        )
        return matched and all(
            facts[k] for k in ("activated", "transition", "destination", "stable")
        )
    return (
        bool(conditions)
        and matched
        and now["stable"]
        and (g["intent"] != "search" or "click" in agent.executed or "navigate" in agent.executed)
    )
