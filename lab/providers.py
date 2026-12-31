import asyncio
from typing import Literal
import shutil
import subprocess
from .store import now
from urllib.parse import urlsplit
import httpx2 as httpx
from pydantic import Field, SecretStr
from .models import Input, Note
from .network import resolve
from .policy import Blocked, origin
from .planners import Model, Decision


class ParseRequest(Input):
    description: Note
    consent: Literal[True]


class GoalHint(Input):
    intent: Literal["navigation", "information", "compare", "search"]
    entity: str = Field(min_length=1, max_length=120)


class Options(Input):
    ollama: Note = ""
    vision: bool = False
    base: Note = ""
    model: Note = ""
    key: SecretStr = SecretStr("")
    timeout: int = Field(15, ge=1, le=60)
    tokens: int = Field(160, ge=64, le=1024)
    temperature: float = Field(0, ge=0, le=1)
    budget: int = Field(0, ge=0, le=100)


async def validate_api(endpoint):
    origin(endpoint)
    u = urlsplit(endpoint)
    if u.scheme != "https" or u.query or u.fragment or u.port not in (443, None):
        raise Blocked("Use a public HTTPS base URL")
    try:
        await asyncio.wait_for(asyncio.to_thread(resolve, u.hostname, 443, False), 4)
    except (OSError, TimeoutError):
        raise Blocked("Could not resolve provider") from None


def hardware():
    data = {}
    try:
        import os

        if os.name == "nt":
            import ctypes

            mem = (ctypes.c_ulonglong * 8)()
            mem[0] = 64
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)):
                data["available_ram_mb"] = mem[2] // 1048576
        else:
            data["available_ram_mb"] = (
                os.sysconf("SC_AVPHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") // 1048576
            )
    except (OSError, AttributeError, ValueError):
        pass
    if path := shutil.which("nvidia-smi"):
        try:
            data["GPU, total/free MiB"] = subprocess.check_output(
                [path, "--query-gpu=name,memory.total,memory.free", "--format=csv,noheader"],
                timeout=3,
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()[:240]
        except (OSError, subprocess.SubprocessError):
            pass
    return data


def routes(app, cfg):
    @app.get("/api/providers")
    async def providers():
        models = []
        online = False
        try:
            async with httpx.AsyncClient(timeout=2, trust_env=False, follow_redirects=False) as c:
                tags = await c.get("http://127.0.0.1:11434/api/tags")
                tags.raise_for_status()
                online = True

                async def inspect(name):
                    show = await c.post("http://127.0.0.1:11434/api/show", json={"model": name})
                    show.raise_for_status()
                    return {
                        "text": "completion" in show.json().get("capabilities", []),
                        "name": name,
                        "vision": "vision" in show.json().get("capabilities", []),
                    }

                models = await asyncio.gather(
                    *(
                        inspect(m["name"])
                        for m in tags.json()["models"][:12]
                        if "cloud" not in m["name"].lower()
                    )
                )
        except (httpx.HTTPError, KeyError, ValueError, TypeError):
            pass
        return {
            "installed": bool(shutil.which("ollama")) or online,
            "validated": bool(app.state.queue.verified and app.state.queue.verified == cfg.ollama),
            "last_test": app.state.queue.last_test,
            "hardware": await asyncio.to_thread(hardware),
            "online": online,
            "models": models,
            "tokens": cfg.tokens,
            "temperature": cfg.temperature,
            "timeout": cfg.timeout,
            "budget": cfg.budget,
            "ollama": cfg.ollama,
            "vision": cfg.vision,
            "external": cfg.external,
            "model": cfg.model,
        }

    def idle():
        if app.state.queue.jobs:
            raise Blocked("Wait for active tests before changing providers")

    @app.put("/api/providers")
    async def configure(data: Options):
        idle()
        if "cloud" in data.ollama.lower():
            raise Blocked("Local models only")
        endpoint = data.base.rstrip("/") + "/chat/completions" if data.base else ""
        if endpoint:
            await validate_api(endpoint)
        if data.budget and not (endpoint and data.key.get_secret_value() and data.model):
            raise Blocked("Set endpoint, model and key together")
        idle()
        for k, v in data.model_dump(exclude={"base", "key"}).items():
            setattr(cfg, k, v)
        app.state.queue.verified = ""
        cfg.endpoint = endpoint
        cfg.key = data.key.get_secret_value() if data.budget else ""
        return {"external": cfg.external}

    @app.delete("/api/providers")
    async def clear():
        idle()
        cfg.key = cfg.endpoint = cfg.model = ""
        cfg.budget = 0
        return {"external": False}

    @app.post("/api/providers/parse")
    async def parse_goal(data: ParseRequest):
        idle()
        q = app.state.queue
        if not cfg.ollama or q.verified != cfg.ollama or "cloud" in cfg.ollama.lower():
            raise Blocked("Verify a local model first")
        try:
            async with httpx.AsyncClient(
                timeout=cfg.timeout, trust_env=False, follow_redirects=False
            ) as c:
                response = await asyncio.wait_for(
                    c.post(
                        "http://127.0.0.1:11434/api/chat",
                        json={
                            "model": cfg.ollama,
                            "stream": False,
                            "format": GoalHint.model_json_schema(),
                            "options": {"temperature": 0, "num_predict": cfg.tokens},
                            "messages": [
                                {
                                    "role": "system",
                                    "content": "Extract the goal intent and literal target name as JSON. No commands.",
                                },
                                {"role": "user", "content": data.description},
                            ],
                        },
                    ),
                    cfg.timeout,
                )
                response.raise_for_status()
                return GoalHint.model_validate_json(response.json()["message"]["content"])
        except Exception:
            q.verified = ""
            raise Blocked("Local goal extraction failed. Validate model again") from None

    @app.post("/api/providers/test/{mode}")
    async def test(mode: str):
        if mode not in ("LOCAL_AI", "EXTERNAL_AI"):
            raise Blocked("Unknown mode")
        idle()
        if mode == "EXTERNAL_AI":
            raise Blocked("Zero-cost policy · external validation disabled")
        q = app.state.queue
        q.verified = ""
        q.last_test = now()
        selected = cfg.ollama
        planner = Model(cfg, {"mode": mode, "transmit": True}, app.state.queue.spend)
        try:
            async with httpx.AsyncClient(
                timeout=cfg.timeout, trust_env=False, follow_redirects=False
            ) as c:
                raw = await asyncio.wait_for(
                    planner.request(
                        c, [{"role": "user", "content": 'Return JSON {"index":0,"basis":"goal"}'}]
                    ),
                    cfg.timeout,
                )
                if Decision.model_validate_json(raw).index != 0:
                    raise ValueError
            if cfg.ollama != selected:
                raise Blocked("Model changed")
            q.verified = selected
            return {"structured": True}
        except Blocked:
            raise
        except Exception:
            raise Blocked("Connection or structured output validation failed") from None
