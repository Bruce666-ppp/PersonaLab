"""Descriptive statistics. Never infer task success from path similarity."""

import hashlib
import json
from itertools import combinations
from . import VERSION

QUESTIONS = [
    "Does the next action depend on page state?",
    "Do paths differ by persona?",
    "Do rules and AI differ?",
    "Does vision change behavior?",
]
NOTICE = "AI 虚拟用户实验不能替代真实人类参与者研究，也不能单独证明网站的实际可用性或真实用户体验。"


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[
        :16
    ]


def freeze(task, persona, data, cfg):
    return dict(
        code_version=VERSION,
        persona_version=digest(persona),
        condition=digest(
            {k: v for k, v in task.items() if k not in ("id", "created", "project_id")}
        ),
        observation=data.observation,
        temperature=cfg.temperature,
        tokens=cfg.tokens,
        model_timeout=cfg.timeout,
        source="Real browser + Rule Engine"
        if data.mode == "DETERMINISTIC"
        else "AI requested · no validated decision",
        questions=QUESTIONS,
        research_limit=NOTICE,
    )


def measures(r):
    s = r["steps"]
    pages = r.get("path", [])
    retries = sum(x["result"] == "retry" for x in s)
    return dict(
        unique_pages=len(set(pages)),
        navigation_depth=max(0, len(pages) - 1),
        invalid_actions=sum(x["result"] == "failed" for x in s),
        model_calls=r["calls_used"],
        recovery_rate=r["recoveries"] / max(retries, r["recoveries"])
        if retries or r["recoveries"]
        else None,
    )


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev = row
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1] + 1, prev[j] + 1, prev[j - 1] + (x != y)))
    return row[-1]


def analysis(rows):
    pairs = []
    for a, b in combinations(rows, 2):
        if a.get("condition", a["task_id"]) != b.get("condition", b["task_id"]):
            continue
        left, right = set(a.get("path", [])), set(b.get("path", []))
        pairs.append(
            dict(
                ids=[a["id"], b["id"]],
                action_distance=distance(*[[s["action"] for s in r["steps"]] for r in (a, b)]),
                page_jaccard=len(left & right) / len(left | right) if left | right else None,
                length_delta=len(b["steps"]) - len(a["steps"]),
                repeat_delta=b["metrics"].get("repeated_attempts", 0)
                - a["metrics"].get("repeated_attempts", 0),
            )
        )
    scored = [
        r
        for r in rows
        if r["task"].get("success") and r["status"] in ("success", "failed", "timeout")
    ]
    annotated = [r for r in rows if "partial" in r]
    return dict(
        n=len(rows),
        scored=len(scored),
        success_rate=sum(r["status"] == "success" for r in scored) / len(scored)
        if scored
        else None,
        partial_rate=sum(r["partial"] for r in annotated) / len(annotated) if annotated else None,
        pairs=pairs,
    )
