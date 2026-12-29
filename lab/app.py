from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from . import VERSION
from .config import Config
from .models import Project, Task
from .policy import Blocked, origin
from .store import Store
from . import personas
from . import runs
from .queue import Queue
from .network import safe_path


def create_app(config=None):
    cfg = config or Config()

    @asynccontextmanager
    async def lifespan(app):
        app.state.store = Store(cfg.root)
        personas.seed(app.state.store)
        app.state.queue = Queue(cfg, app.state.store)
        try:
            yield
        finally:
            await app.state.queue.close()
            app.state.store.db.dispose()

    app = FastAPI(
        title="PersonaLab", version=VERSION, lifespan=lifespan, docs_url=None, redoc_url=None
    )

    @app.middleware("http")
    async def protect(request: Request, call_next):
        if request.url.hostname not in {"127.0.0.1", "localhost"}:
            return JSONResponse({"detail": "Local use only"}, 403)
        headers = request.headers
        length = headers.get("content-length", "0")
        if (
            "transfer-encoding" in headers
            or not length.isdigit()
            or len(length) > 7
            or int(length) > 65536
        ):
            return JSONResponse({"detail": "Request too large"}, 413)
        if headers.get("sec-fetch-site", "same-origin") not in {"same-origin", "none"} or (
            headers.get("origin") and headers["origin"] != "http://" + headers["host"]
        ):
            return JSONResponse({"detail": "Cross-origin request denied"}, 403)
        if request.method not in {"GET", "HEAD"} and headers.get("x-personalab") != "1":
            return JSONResponse({"detail": "Missing application header"}, 403)
        response = await call_next(request)
        response.headers.update(
            {
                "X-Content-Type-Options": "nosniff",
                "X-Frame-Options": "DENY",
                "Cache-Control": "no-store",
                "Referrer-Policy": "no-referrer",
                "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'",
            }
        )
        return response

    @app.exception_handler(Blocked)
    async def denied(request, exc):
        return JSONResponse({"detail": str(exc)}, 422)

    @app.exception_handler(RequestValidationError)
    async def bad(request, exc):
        e = exc.errors()[0]
        return JSONResponse({"detail": ".".join(map(str, e["loc"])) + " " + e["msg"]}, 422)

    @app.get("/api/health")
    async def health():
        return {
            "status": "ready",
            "demo": cfg.demo,
            "version": VERSION,
            "loopback": cfg.local,
            "workers": cfg.workers,
            "retention": cfg.retention,
            "ollama": cfg.ollama,
            "vision": cfg.vision,
            "external": cfg.external,
            "budget": cfg.budget,
        }

    @app.get("/api/projects")
    async def projects():
        return app.state.store.all("project")

    @app.post("/api/projects", status_code=201)
    async def project(data: Project):
        origin(data.url, cfg.local)
        safe_path(data.url)
        return app.state.store.put("project", data.model_dump())

    @app.put("/api/projects/{id}")
    async def edit_project(id: str, data: Project):
        safe_path(data.url)
        old = app.state.store.get("project", id)
        if origin(data.url, cfg.local) != origin(old["url"], cfg.local):
            raise Blocked("Create a new project to change the allowed origin")
        return app.state.store.put("project", {**old, **data.model_dump()})

    @app.get("/api/tasks")
    async def tasks():
        return app.state.store.all("task")

    @app.post("/api/tasks", status_code=201)
    async def task(data: Task):
        safe_path(data.url)
        p = app.state.store.get("project", data.project_id)
        if (
            origin(data.url, cfg.local) != origin(p["url"], cfg.local)
            or data.allowed_domain != urlsplit(data.url).netloc
        ):
            raise Blocked("Target and allowed domain must match project origin")
        return app.state.store.put("task", data.model_dump())

    personas.routes(app)
    runs.routes(app)
    dist = Path(__file__).resolve().parents[1] / "web" / "dist"
    if dist.is_dir():
        app.mount("/", StaticFiles(directory=dist, html=True))
    return app
