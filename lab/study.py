import csv
from .research import analysis, NOTICE as RESEARCH_LIMIT
import io
import json
from base64 import b64encode
from html import escape
from .reports import pdf
from fastapi import HTTPException, Response
from .evaluation import ACTIVE

NOTICE = (
    RESEARCH_LIMIT
    + " AI-generated personas and simulated behavior are not substitutes for empirical human-subject usability research."
)
HEADINGS = [
    "Executive summary|Persona comparison|Persona|Outcome|Actions|Seconds|Errors|Navigation|Issues|Evidence and recommendations|Step timeline|Simulated feedback|Limitations|Measured time includes system overhead. Validate findings with people. Restricted resources can affect rendering.",
    "执行摘要|画像对比|画像|结果|操作|秒|错误|导航|问题|证据与建议|步骤记录|模拟反馈|研究限制|计时包含系统开销。请与真实用户验证。资源限制可能影响页面显示。",
    "執行摘要|人物比較|人物|結果|操作|秒|錯誤|導覽|問題|證據與建議|步驟紀錄|模擬回饋|研究限制|計時包含系統開銷。請與真實使用者驗證。資源限制可能影響頁面顯示。",
]
ORDER = ["Critical", "Major", "Moderate", "Minor", "Observation"]


def safe(x):
    return escape(str(x))


def comparison(r):
    return [
        r["persona"]["name"],
        r["status"],
        len(r["steps"]),
        round(r["elapsed_ms"] / 1000, 2),
        r["metrics"]["errors"],
        " → ".join(r.get("path", []) or [s["action"] for s in r["steps"]]),
        len(r["issues"]),
    ]


def sheet(rows, labels):
    f = io.StringIO()
    writer = csv.writer(f)
    writer.writerow(
        [*labels[2:9], "Mode", "Model", "Objective", "Feedback", "Findings", "Limitations"]
    )
    for r in rows:
        cells = comparison(r) + [
            r["mode"],
            r.get("model_name", ""),
            r["task"]["description"],
            json.dumps(r.get("feedback", []), ensure_ascii=False),
            json.dumps(r["issues"], ensure_ascii=False),
            NOTICE,
        ]
        writer.writerow(
            [
                ("'" + str(x)) if str(x).lstrip().startswith(("=", "+", "-", "@")) else x
                for x in cells
            ]
        )
    return f.getvalue().encode("utf-8-sig")


def render(rows, folder, h):
    r = rows[0]
    task = r["task"]
    verified = sum(a["status"] == "success" for a in rows)
    body = (
        f"""<!doctype html><meta charset=utf-8><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
    <title>PersonaLab · {safe(task["title"])}</title>
    <style>body{{font:15px/1.6 system-ui;color:#101827;max-width:1080px;margin:auto;padding:4%;overflow-wrap:anywhere}}header{{background:#101827;color:white;padding:24px}}h2{{margin-top:32px;border-bottom:3px solid #77e3ca}}td,th,article{{text-align:left;vertical-align:top;padding:10px;border-bottom:1px solid #ccd}}table{{border-collapse:collapse;width:100%}}img{{width:78%}}article,figure{{break-inside:avoid}}@page{{size:A4;margin:12mm}}</style>
    <header>PersonaLab / {r["mode"]} · {safe(r.get("model_name", ""))} · {safe(task.get("exploration", "guided"))}
    <h1>{safe(task["title"])}</h1>{safe(task["url"])} · {r["created"]}</header>
    <h2>{h[0]}</h2>{safe(task["description"])}<p>{h[2]} × {len(set(a["persona_id"] for a in rows))} · {h[3]} ✓ {verified}/{len(rows)} · {h[8]} × {sum(len(a["issues"]) for a in rows)}</p>
    <p>{h[13]}</p><h2>{h[1]}</h2><table><tr>"""
        + "".join(f"<th>{x}</th>" for x in h[2:9])
        + "</tr>"
    )
    for a in rows:
        body += "<tr>" + "".join(f"<td>{safe(x)}</td>" for x in comparison(a)) + "</tr>"
    body += "</table>"
    body += verdict(rows)
    body += "<p>" + NOTICE + "</p><p>" + safe(" · ".join(r.get("questions", []))) + "</p>"
    body += (
        "<details><summary>JSON</summary><p>"
        + safe(json.dumps(analysis(rows), ensure_ascii=False))
        + "</p></details>"
    )
    for a in rows:
        body += (
            "<details><summary>"
            + safe(a.get("source", "Legacy") + " · " + a.get("observation", "—"))
            + "</summary>"
            + safe(
                json.dumps(
                    {
                        k: a.get(k)
                        for k in [
                            "code_version",
                            "condition",
                            "persona_version",
                            "persona",
                            "task",
                            "metrics",
                            "calls",
                            "temperature",
                            "tokens",
                            "model_timeout",
                        ]
                    },
                    ensure_ascii=False,
                )
            )
            + "</details>"
        )
    for a in rows:
        body += f'<p>{safe(a["persona"]["name"])} · {h[4]} <meter max="{task["max_steps"]}" value="{len(a["steps"])}"></meter> {len(a["steps"])}</p>'
    body += f"<h2>{h[9]}</h2>"
    body += [
        "Critical · immediate safety impact. Major · blocked action. Moderate · needs investigation. Minor · recovered. Observation · context only.",
        "严重 · 即时安全影响。重大 · 操作受阻。中等 · 有待调查。轻微 · 已恢复。观察 · 仅供参考。",
        "嚴重 · 即時安全影響。重大 · 操作受阻。中等 · 有待調查。輕微 · 已恢復。觀察 · 僅供參考。",
    ][{"en": 0, "zh-CN": 1, "zh-TW": 2}[task.get("language", "en")]]
    findings = [(a, i) for a in rows for i in a["issues"]]
    for a, i in sorted(
        findings,
        key=lambda pair: ORDER.index(pair[1]["severity"]) if pair[1]["severity"] in ORDER else 5,
    ):
        body += f"<article><b>{safe(i['severity'])} · {safe(i['title'])}</b><br>{safe(a['persona']['name'])} · {safe(i.get('evidence_type', i['level']))} · {safe(i.get('confidence', ''))} · {safe(i.get('url') or '')} "
        for n in i["steps"]:
            body += f'<a href="#{a["id"]}-{n}">#{n}</a> '
        if task.get("language", "en") != "en" and i["title"] == "Resources restricted by runner":
            body += "<p>运行器限制资源。页面可能显示不完整，请先核对原始页面，再判断是否存在设计问题。</p></article>"
        else:
            body += (
                f"<p>{safe(i['recommendation'])}</p><p>{safe(i.get('retest', ''))}</p></article>"
            )
    for a in rows:
        body += f"<h2>{h[10]} · {safe(a['persona']['name'])}</h2>{safe(a['persona']['assumptions'])}<p>{safe(a['error'])}</p>"
        for step in a["steps"]:
            n = step["id"]
            body += f'<figure id="{a["id"]}-{n}"><b>#{n} {safe(step["action"])} · {safe(step["target"])}</b> / {safe(step["result"])}<p>{safe(step["reason"])} · {safe(step["error"])}</p>'
            body += f"<p>{safe((step.get('dom') or {}).get('url', ''))} · {safe((step.get('dom') or {}).get('title', ''))}</p>"
            body += checks(step, task.get("language", "en") != "en")
            if step["screenshot"]:
                path = folder(a) / step["screenshot"]
                if path.is_file():
                    body += f'<img alt="{n}" src="data:image/jpeg;base64,{b64encode(path.read_bytes()).decode()}">'
            body += "</figure>"
        if a.get("feedback"):
            body += f"<h3>{h[11]}</h3>" + safe(json.dumps(a["feedback"], ensure_ascii=False))
    return body + f"<h2>{h[12]}</h2>{h[13]}<p>{NOTICE}</p>"


async def export(q, r, fmt):
    rows = [a for a in q.store.all("run") if a["batch"] == r["batch"]]
    if any(a["status"] in ACTIVE for a in rows):
        raise HTTPException(409, "Wait for the full batch")
    if fmt not in {"json", "csv", "pdf", "html"}:
        raise HTTPException(404)
    labels = HEADINGS[{"en": 0, "zh-CN": 1, "zh-TW": 2}[r["task"].get("language", "en")]].split("|")
    if fmt == "csv":
        data = sheet(rows, labels)
    elif fmt == "json":
        data = json.dumps(
            {"limitations": NOTICE, "runs": rows, "analysis": analysis(rows)}, ensure_ascii=False
        )
    else:
        if sum(len(a["steps"]) for a in rows) > 160:
            raise HTTPException(413, "Use individual exports or batch JSON for large studies")
        data = render(rows, q.folder, labels)
        if fmt == "pdf":
            async with q.pdf_lock:
                data = await pdf(data, q.cfg.channel)
    return Response(
        data,
        media_type={
            "json": "application/json",
            "csv": "text/csv",
            "pdf": "application/pdf",
            "html": "text/html",
        }[fmt],
        headers={"Content-Disposition": f'attachment; filename="study-{r["batch"][:8]}.{fmt}"'},
    )


def checks(step, zh):
    labels = {
        "activated": "已执行点击",
        "transition": "状态已变化",
        "destination": "目标已确认",
        "stable": "页面稳定",
        "success": "任务完成",
    }
    html = " · ".join(
        ("✓ " if v else "✗ ") + safe(labels.get(k, k) if zh else k)
        for k, v in step.get("checks", {}).items()
    )
    if step.get("candidates"):
        html += "<details><summary>" + ("候选评分" if zh else "Candidate scores") + "</summary>"
        html += (
            "".join(
                f"<p>{safe(c['label'])} · {c['score']} ({c['relevance']} + {c['strategy_bonus']} + {c['score'] - c['relevance'] - c['strategy_bonus']})</p>"
                for c in step["candidates"][:6]
            )
            + "</details>"
        )
    return html


def verdict(rows):
    zh = rows[0]["task"].get("language", "en") != "en"

    def tr(en, cn):
        return cn if zh else en

    html = "<h2>" + tr("What the evidence shows", "证据解读") + "</h2>"
    statuses = {
        "success": "已验证成功",
        "failed": "失败",
        "review": "待复核",
        "partial": "部分完成",
        "blocked": "环境受限",
        "timeout": "超时",
    }
    same = len({tuple(r.get("route", [])) for r in rows}) == 1
    if len(rows) > 1:
        html += (
            "<b>"
            + (
                tr("Same control sequence across runs", "各次操作控件序列相同")
                if same
                else tr("Control sequences differ", "操作控件序列存在差异")
            )
            + "</b>"
        )
    for r in rows:
        v = r.get("verification", {})
        label = statuses.get(r["status"], r["status"]) if zh else r["status"]
        html += f"<article><b>{safe(r['persona']['name'])} · {safe(r['persona']['strategy'])} · {safe(label)}</b><p>{safe(' → '.join(r.get('route', [])) or '—')}</p>"
        html += "".join("<p>" + safe(note) + "</p>" for note in r.get("brief", []))
        if v.get("initial_match_risk") and not r.get("brief"):
            html += tr(
                "The entry page already contained the target phrase. Text alone could give a false positive. Retest with an exact destination path.",
                "起始页已有目标文字，仅检查文字会误判。复测时保留精确路径条件。",
            )
        if r["steps"]:
            last = r["steps"][-1]
            html += f'<p><a href="#{r["id"]}-{last["id"]}">#{last["id"]}</a> {checks(last, zh)}</p>'
            if v.get("render_limited"):
                html += tr(
                    "Restricted resources may hide controls or change layout. Compare with an authorized full rendering before attributing friction to design.",
                    "资源受限可能隐藏控件或改变布局。先与授权环境完整渲染结果对照，再判断设计影响。",
                ) + safe((last.get("dom") or {}).get("restricted", {}))
            if r["status"] != "success":
                html += tr(
                    "Review the last capture and candidate labels. Confirm the route, then retest with the same viewport.",
                    "查看最后截图和候选标签，核实入口和路径后在相同视口复测。",
                )
        html += "</article>"
    html += (
        "<p>"
        + tr(
            "Execution time measures software, not people. These events alone do not establish a usability defect.",
            "耗时为程序执行时间。仅凭这些记录不足以确认真人使用障碍。",
        )
        + "</p>"
    )
    return html
