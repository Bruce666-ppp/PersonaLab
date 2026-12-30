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
    body += "<p>" + NOTICE + "</p><p>" + safe(" · ".join(r.get("questions", []))) + "</p>"
    body += "<p>" + safe(json.dumps(analysis(rows), ensure_ascii=False)) + "</p>"
    for a in rows:
        body += (
            "<details open><summary>"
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
        body += f"<p>{safe(i['recommendation'])}</p></article>"
    for a in rows:
        body += f"<h2>{h[10]} · {safe(a['persona']['name'])}</h2>{safe(a['persona']['assumptions'])}<p>{safe(a['error'])}</p>"
        for step in a["steps"]:
            n = step["id"]
            body += f'<figure id="{a["id"]}-{n}"><b>#{n} {safe(step["action"])} · {safe(step["target"])}</b> / {safe(step["result"])}<p>{safe(step["reason"])} · {safe(step["error"])}</p>'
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
