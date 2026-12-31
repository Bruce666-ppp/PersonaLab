from collections import Counter
from .research import measures
from hashlib import sha256
import json

ACTIVE = {"queued", "running", "paused", "cancelling"}
LIMITATIONS = [
    "Personas encode editable assumptions. Validate behavioral hypotheses with people.",
    "The runner checks browser facts. Automated DOM warnings do not establish WCAG compliance.",
    "Cross-origin assets, redirects, forms and writes are restricted. The page may render differently.",
    "Timing includes browser startup. Network, strategy and environment changes may explain differences.",
    "Screenshots are masked best-effort. Review evidence before sharing.",
]


def evaluate(run):
    steps = run["steps"]
    issues = {}
    pages = []
    for step in steps:
        dom = step["dom"] or {}
        if step.get("capture_error"):
            issues["capture" + str(step["id"])] = {
                "title": step["capture_error"],
                "level": "Confirmed observation",
                "severity": "info",
                "steps": [step["id"]],
                "recommendation": "Use the DOM record for this step. Check storage, image limits and page readiness before retrying.",
            }
        if dom.get("url") and (not pages or pages[-1] != dom["url"]):
            pages.append(dom["url"])
        for warning in dom.get("warnings", []):
            key = dom["url"] + " · " + warning
            issue = issues.setdefault(
                key,
                {
                    "title": warning,
                    "level": "Confirmed observation",
                    "severity": "medium",
                    "steps": [],
                    "recommendation": "Review this node in the accessibility tree. Supply missing semantics where needed.",
                },
            )
            issue["steps"].append(step["id"])
        if dom.get("blocked"):
            issues.setdefault(
                "restricted",
                {
                    "title": "Resources restricted by runner",
                    "level": "Confirmed observation",
                    "severity": "info",
                    "steps": [step["id"]],
                    "recommendation": "Check the rendered page against the authorized target before interpreting results.",
                },
            )
        if step["error"]:
            issues["step" + str(step["id"])] = {
                "title": step["error"],
                "severity": "low" if step["result"] == "retry" else "high",
                "level": "Confirmed observation",
                "steps": [step["id"]],
                "recommendation": "Review the target, page state, action policy and wait time at this step.",
            }
    if run["status"] in {"failed", "timeout", "interrupted"}:
        issues["cause"] = {
            "title": "Cause of incomplete journey needs review",
            "severity": "medium",
            "level": "Hypothesis",
            "steps": [len(steps)] if steps else [],
            "recommendation": "Check configuration, runner availability and the page with a human before attributing a design issue.",
        }
    errors = sum(bool(s["error"]) for s in steps)
    if run["error"] and run["status"] != "cancelled" and (not steps or not steps[-1]["error"]):
        errors += 1
    run["metrics"] = {
        "success": run["status"] == "success",
        "steps": len(steps),
        "elapsed_ms": run["elapsed_ms"],
        "errors": errors,
        "recoveries": run["recoveries"],
        "navigation_changes": max(0, len(pages) - 1),
        "accessibility_warnings": sum(" · " in k for k in issues),
    }
    run["issues"] = list(issues.values())
    if run.get("model_review"):
        run["issues"].append(run["model_review"])
    seen = set()
    repeated = 0
    for s in steps:
        key = ((s["dom"] or {}).get("url"), s["action"], s.get("target"))
        repeated += key in seen
        seen.add(key)
    run["metrics"].update(
        backtracks=sum(s["action"] == "back" for s in steps),
        repeated_attempts=repeated,
        failed_actions=sum(bool(s["error"]) for s in steps),
        form_errors=max(((s["dom"] or {}).get("invalid", 0) for s in steps), default=0),
        abandoned=int(
            run["status"] in ("cancelled", "interrupted")
            or any(s["action"] == "blocker" for s in steps)
        ),
    )
    run["path"] = pages
    if run["task"].get("milestone"):
        run["partial"] = run["status"] != "success" and any(
            s["checks"].get("milestone") for s in steps
        )
    run["metrics"].update(measures(run))
    for issue in run["issues"]:
        step = steps[issue["steps"][0] - 1] if issue["steps"] else {}
        automatic = issue["title"] in (step.get("dom") or {}).get("warnings", [])
        inferred = issue["level"] == "Hypothesis"
        category = (
            "AI Inference"
            if issue is run.get("model_review")
            else "Hypothesis"
            if inferred
            else "Automated Accessibility Check"
            if automatic
            else "Direct Observation"
        )
        severity = {"high": "Major", "medium": "Moderate", "low": "Minor", "info": "Observation"}[
            issue["severity"]
        ]
        issue.update(
            severity=severity,
            persona=run["persona"]["name"],
            url=(step.get("dom") or {}).get("url"),
            screenshot=step.get("screenshot"),
            action=step.get("action"),
            observed=step.get("error") or issue["title"] if not inferred else run["status"],
            confidence="Needs validation" if inferred or automatic else "Recorded event",
            evidence_type=category,
            description=issue["title"],
        )
    nav = run.get("goal", {}).get("intent") == "navigation"
    initial = (steps[0].get("dom") or {}) if steps else {}
    entity = run.get("goal", {}).get("entity", "")
    restricted = any((s["dom"] or {}).get("blocked") for s in steps)
    run["verification"] = {
        "status": run["status"],
        "initial_match_risk": bool(
            nav and entity and entity.casefold() in initial.get("text", "").casefold()
        ),
        "evidence_step": len(steps) if steps else None,
        "checks": steps[-1]["checks"] if steps else {},
        "render_limited": restricted,
    }
    run["route"] = [
        s["target"]
        for s in steps
        if s["action"] in ("click", "navigate", "select", "fill") and not s["error"]
    ]
    zh = run["task"].get("language", "en") != "en"

    def tr(en, cn):
        return cn if zh else en

    brief = []
    if nav and steps:
        if run["verification"]["initial_match_risk"]:
            brief.append(
                tr(
                    "The starting page already showed the target. Require both activation and a destination check.",
                    "首页已出现目标文字。应同时核验实际点击及到达状态。",
                )
            )
        choice = next(
            (s for s in steps if s["action"] in ("click", "navigate") and s.get("candidates")), None
        )
        if choice:
            matches = list(
                dict.fromkeys(c["label"] for c in choice["candidates"] if c["relevance"] >= 82)
            )
            if len(matches) > 1:
                brief.append(
                    tr("Observation · multiple matching labels", "观察事实 · 有多个匹配标签")
                    + " · "
                    + " / ".join(matches[:4])
                    + f" (#{choice['id']})"
                )
                brief.append(
                    tr(
                        "Design hypothesis · users may expect different destinations. Check that equivalent links lead to the same place and ask participants to predict each destination before clicking.",
                        "设计假设 · 用户可能预期不同的目的地。请核对同义入口是否指向同一页面，复测时请参与者在点击前预测各入口去向。",
                    )
                )
        if run["status"] == "success":
            brief.append(
                tr("Verified in the browser", "浏览器已验证")
                + " · "
                + (steps[-1]["dom"] or {}).get("url", "")
            )
        else:
            brief.append(
                tr(
                    "Compare the final URL and heading against the target. Retest after checking the accessible label and link destination.",
                    "请将最后网址、标题与目标对照，检查无障碍名称与链接指向后复测。",
                )
            )
    if restricted:
        brief.append(
            tr(
                "Environment limit · blocked resources may change layout. Verify on an authorized full rendering before changing the design.",
                "环境限制 · 资源拦截可能改变布局。调整设计前先在完整授权环境对照复测。",
            )
        )
    run["brief"] = brief
    for issue in run["issues"]:
        issue["strategy"] = run["persona"]["strategy"]
        issue["retest"] = (
            "Repeat with the same goal and viewport. Check the cited control and compare the resulting destination."
        )
        if restricted:
            issue["confidence"] = "Limited · restricted rendering"
    run["summary"] = (
        f"{run['persona']['name']} · {run['status']} after {len(steps)} recorded steps. {run['error']}".strip()
    )
    run["limitations"] = LIMITATIONS + ([run["review_error"]] if run.get("review_error") else [])


def summary(r):
    return {
        k: v for k, v in r.items() if k not in ("steps", "issues", "limitations", "task", "persona")
    } | {
        "title": r["task"]["title"],
        "persona_name": r["persona"]["name"],
        "step_count": len(r["steps"]),
        "last_step": r["steps"][-1]["action"] if r["steps"] else "",
    }


def fingerprint(step):
    payload = json.dumps(
        [step["dom"], step["action"], step["result"], step.get("image_digest")],
        sort_keys=True,
        ensure_ascii=False,
    )
    return sha256(payload.encode()).hexdigest()


def compare(a, b, history):
    def titles(r):
        return {i["title"] for i in r["issues"]}

    left = {s["id"]: fingerprint(s) for s in a["steps"]}
    right = {s["id"]: fingerprint(s) for s in b["steps"]}
    comparable = [
        r
        for r in history
        if r["task_id"] == b["task_id"]
        and r["persona"] == b["persona"]
        and r["mode"] == b["mode"]
        and r["status"] in ("success", "failed", "timeout")
    ]
    statuses = Counter(r["status"] for r in comparable)
    n = len(comparable)
    return {
        "from": a["status"],
        "to": b["status"],
        "delta": {
            k: v - a["metrics"].get(k, 0)
            for k, v in b["metrics"].items()
            if k != "success" and isinstance(v, (int, float)) and a["metrics"].get(k, 0) is not None
        },
        "added": sorted(titles(b) - titles(a)),
        "removed": sorted(titles(a) - titles(b)),
        "evidence_changed": [
            k for k in sorted(left.keys() | right.keys()) if left.get(k) != right.get(k)
        ],
        "same_configuration": a["persona"] == b["persona"] and a["mode"] == b["mode"],
        "sample": n,
        "success_rate": statuses["success"] / n if n else None,
        "consistency": max(statuses.values()) / n if n > 1 else None,
        "note": LIMITATIONS[3],
    }
