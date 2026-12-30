from base64 import b64encode
from html import escape
import json
from playwright.async_api import async_playwright


def render(r, folder):
    def dump(obj):
        return escape(json.dumps(obj, ensure_ascii=False, indent=2))

    timeline = ""
    for s in r["steps"]:
        image = ""
        if s["screenshot"]:
            path = folder / s["screenshot"]
            if path.is_file():
                data = b64encode(path.read_bytes()).decode()
                image = f'<img alt="Browser evidence for step {s["id"]}" src="data:image/jpeg;base64,{data}">'
        timeline += f"""<article id="s{s["id"]}"><h3>{s["id"]:02} · {escape(s["action"])} {escape(s["target"])} / {s["result"]}</h3>
        <p>{escape(s["reason"])} · {s["timestamp"]} · {s["elapsed_ms"]} ms · {s["source"]}</p>
        <strong>{escape(s["error"])}</strong>{image}<details><summary>DOM evidence</summary><pre>{dump(s["dom"])}</pre></details></article>"""
    findings = ""
    for issue in r["issues"]:
        links = " ".join(f'<a href="#s{i}">Step {i}</a>' for i in issue["steps"])
        findings += f"""<article><b>{escape(issue["title"])}</b> · {issue["severity"]} · {issue["level"]} {links}
        <p>{escape(issue["recommendation"])}</p></article>"""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta http-equiv="Content-Security-Policy" content="default-src 'none';img-src data:;style-src 'unsafe-inline'">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>PersonaLab · {escape(r["task"]["title"])}</title><style>
    body{{max-width:900px;margin:36px auto;padding:0 6%;color:#101827;font:16px/1.55 system-ui;overflow-wrap:anywhere}}
    header{{background:#101827;color:#77e3ca;padding:24px;border-radius:15px}}h2{{margin-top:36px}}
    img{{width:100%;border:1px solid #ccd6df}}article,pre{{padding:16px;background:#f1f6f7;white-space:pre-wrap;margin:12px 0}}
    article{{white-space:normal;break-inside:avoid}}pre{{font-size:12px}}a{{color:#126358}}@page{{size:A4;margin:14mm}}
    </style></head><body><header>PersonaLab / UX study · {r["mode"]}<h1>{escape(r["task"]["title"])}</h1>{r["created"]} · {r["id"]}</header>
    <p>AI 虚拟用户实验不能替代真实人类参与者研究，也不能单独证明网站的实际可用性或真实用户体验。</p>
    <pre>{dump(dict(source=r.get("source"), questions=r.get("questions"), version=r.get("code_version"), model=r.get("model_name"), observation=r.get("observation"), persona_version=r.get("persona_version")))}</pre>
    <h2>Executive summary</h2><p>{escape(r["summary"])}</p>
    <h2>Task results</h2><pre>{dump(r["metrics"])}</pre>
    <h2>Detected issues and recommendations</h2>{findings or "<p>No issues detected by these checks.</p>"}
    <h2>Step timeline and screenshot evidence</h2>{timeline}
    <h2>Test configuration</h2><pre>{dump(r["task"])}</pre>
    <p>Model calls used {r["calls_used"]} / {r["calls"]} · Screenshots {r["screenshots"]} · Trace {r["trace"]}</p>
    <h2>Persona assumptions</h2><pre>{dump(r["persona"])}</pre>
    <h2>Limitations</h2><ul>{"".join("<li>" + escape(x) + "</li>" for x in r["limitations"])}</ul></body></html>"""


async def pdf(html, channel):
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel=channel, chromium_sandbox=True)
        try:
            page = await browser.new_page(java_script_enabled=False, offline=True)
            await page.set_content(html, timeout=12000)
            return await page.pdf(format="A4", print_background=True)
        finally:
            await browser.close()
