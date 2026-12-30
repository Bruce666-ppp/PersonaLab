import asyncio
from urllib.parse import urlsplit
import httpx2 as httpx
from pydantic import Field, SecretStr
from .models import Input, Note
from .network import resolve
from .policy import Blocked, origin
from .planners import Model, Decision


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
                    return {"name": name, "vision": "vision" in show.json().get("capabilities", [])}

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
        cfg.endpoint = endpoint
        cfg.key = data.key.get_secret_value() if data.budget else ""
        return {"external": cfg.external}

    @app.delete("/api/providers")
    async def clear():
        idle()
        cfg.key = cfg.endpoint = cfg.model = ""
        cfg.budget = 0
        return {"external": False}

    @app.post("/api/providers/test/{mode}")
    async def test(mode: str):
        if mode not in ("LOCAL_AI", "EXTERNAL_AI"):
            raise Blocked("Unknown mode")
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
            return {"structured": True}
        except Blocked:
            raise
        except Exception:
            raise Blocked("Connection or structured output validation failed") from None
