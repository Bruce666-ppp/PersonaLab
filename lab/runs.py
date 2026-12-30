import asyncio
import re
from fastapi import HTTPException, Response
from fastapi.responses import FileResponse, JSONResponse
from playwright.async_api import Error

from .evaluation import compare, summary, ACTIVE
from .models import Launch
from . import study
from .reports import render, pdf


def routes(app):
    def ready(id):
        r = app.state.store.get("run", id)
        if r["status"] in ACTIVE:
            raise HTTPException(409, "Run is still active")
        return r

    @app.post("/api/runs", status_code=202)
    async def launch(data: Launch):
        return app.state.queue.launch(data)

    @app.get("/api/runs")
    async def history():
        return [summary(r) for r in app.state.store.all("run")]

    @app.get("/api/runs/{id}")
    async def detail(id: str):
        return app.state.store.get("run", id)

    @app.post("/api/runs/{id}/pause")
    async def pause(id: str):
        return app.state.queue.toggle(id, True)

    @app.post("/api/runs/{id}/resume")
    async def resume(id: str):
        return app.state.queue.toggle(id, False)

    @app.post("/api/runs/{id}/cancel")
    async def cancel(id: str):
        return app.state.queue.cancel(id)

    @app.get("/api/runs/{id}/compare/{prior}")
    async def comparison(id: str, prior: str):
        a, b = ready(prior), ready(id)
        if a["task_id"] != b["task_id"] or id == prior:
            raise HTTPException(422, "Choose two runs of the same task")
        return compare(a, b, app.state.store.all("run"))

    @app.get("/api/runs/{id}/evidence/{name}")
    async def evidence(id: str, name: str):
        r = app.state.store.get("run", id)
        folder = app.state.queue.folder(r)
        if (
            not re.fullmatch(r"(?:[1-9][0-9]?\.jpg|trace\.zip)", name)
            or not (folder / name).is_file()
        ):
            raise HTTPException(404, "Evidence unavailable")
        return FileResponse(folder / name, filename=name if name.endswith("zip") else None)

    @app.delete("/api/runs/{id}/evidence")
    async def purge(id: str):
        app.state.queue.purge(ready(id))
        return {"expired": True}

    @app.get("/api/runs/{id}/research/{other}")
    async def pair(id: str, other: str):
        from .research import analysis

        a, b = ready(id), ready(other)
        if id == other or not a.get("condition") or a["condition"] != b.get("condition"):
            raise HTTPException(422, "Choose matching experimental conditions")
        return analysis([a, b])

    @app.get("/api/runs/{id}/study.{fmt}")
    async def batch(id: str, fmt: str):
        return await study.export(app.state.queue, ready(id), fmt)

    @app.get("/api/runs/{id}/report.{fmt}")
    async def export(id: str, fmt: str):
        r = ready(id)
        headers = {"Content-Disposition": f'attachment; filename="personalab-{id[:8]}.{fmt}"'}
        if fmt == "json":
            return JSONResponse(r, headers=headers)
        if fmt not in {"html", "pdf"}:
            raise HTTPException(404, "Unknown report format")
        q = app.state.queue
        html = render(r, q.folder(r))
        if fmt == "html":
            return Response(html, media_type="text/html", headers=headers)
        async with q.pdf_lock:
            try:
                data = await asyncio.wait_for(pdf(html, q.cfg.channel), 30)
            except (Error, TimeoutError):
                raise HTTPException(503, "PDF failed. Print the HTML report locally") from None
        return Response(data, media_type="application/pdf", headers=headers)
