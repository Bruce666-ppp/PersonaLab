from collections import Counter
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
        "delta": {k: v - a["metrics"][k] for k, v in b["metrics"].items() if k != "success"},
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
