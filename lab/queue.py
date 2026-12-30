import asyncio
from datetime import datetime, timezone
from hashlib import sha256
from itertools import product
from time import monotonic
from uuid import uuid4

from fastapi import HTTPException
from playwright.async_api import Error

from .agent import Agent
from .explore import Explorer
from .planners import explain_local
from .evaluation import evaluate, summary, ACTIVE
from .policy import Blocked, origin
from .store import now


class Queue:
    def __init__(self, cfg, store):
        self.cfg, self.store = cfg, store
        self.jobs = {}
        self.control = {}
        self.slots = asyncio.Semaphore(cfg.workers)
        self.pdf_lock = asyncio.Semaphore(1)
        for r in store.all("run"):
            if r["status"] in ACTIVE:
                self.finish(r, "interrupted", "Stopped during server restart")
            age = datetime.now(timezone.utc) - datetime.fromisoformat(r["created"])
            if cfg.retention and age.days >= cfg.retention and not r.get("expired"):
                self.purge(r)

    def folder(self, r):
        return self.cfg.root / "evidence" / r["id"]

    def purge(self, r):
        for f in self.folder(r).glob("*.jpg"):
            f.unlink(missing_ok=True)
        (self.folder(r) / "trace.zip").unlink(missing_ok=True)
        for step in r["steps"]:
            step["screenshot"] = None
        r["expired"] = True
        self.store.put("run", r)

    def spend(self):
        day = datetime.now(timezone.utc).date().isoformat()
        used = next((v["used"] for v in self.store.all("spend") if v["id"] == day), 0)
        if used >= self.cfg.budget:
            raise Blocked("Daily API call budget exhausted")
        self.store.put("spend", {"id": day, "used": used + 1})

    def launch(self, data):
        if len(self.jobs) + data.repeats * len(data.persona_ids) > 32:
            raise HTTPException(429, "Queue full. Try again after a run finishes")
        if data.mode == "LOCAL_AI" and not self.cfg.ollama:
            raise Blocked("No local model configured. Use deterministic mode")
        if data.explain and data.mode != "LOCAL_AI":
            raise Blocked("Model explanation is local-only")
        if data.mode == "EXTERNAL_AI" and (not self.cfg.external or not data.transmit):
            raise Blocked("External AI disabled or sharing not authorized")
        task = self.store.get("task", data.task_id)
        origin(task["url"], self.cfg.local)
        people = [self.store.get("persona", pid) for pid in dict.fromkeys(data.persona_ids)]
        batch = uuid4().hex
        rows = []
        for i, p in product(range(data.repeats), people):
            r = self.store.put(
                "run",
                data.model_dump(exclude={"persona_ids"})
                | {
                    "batch": batch,
                    "model_name": {
                        "DETERMINISTIC": "Rules",
                        "LOCAL_AI": self.cfg.ollama,
                        "EXTERNAL_AI": self.cfg.model,
                    }[data.mode],
                    "repeat": i + 1,
                    "project_id": task["project_id"],
                    "task": task,
                    "persona": p,
                    "persona_id": p["id"],
                    "status": "queued",
                    "error": "",
                    "steps": [],
                    "calls_used": 0,
                    "elapsed_ms": 0,
                    "recoveries": 0,
                    "issues": [],
                    "metrics": {},
                    "started": None,
                    "finished": None,
                },
            )
            rows.append(summary(r))
            job = asyncio.create_task(self.run(r))
            self.jobs[r["id"]] = job
            job.add_done_callback(lambda _, rid=r["id"]: self.jobs.pop(rid, None))
        return rows

    def finish(self, r, status, error=""):
        r.update(status=status, error=error, finished=now())
        evaluate(r)
        self.store.put("run", r)

    async def run(self, r):
        async with self.slots:
            r.update(status="running", started=now())
            start = monotonic()

            gate = asyncio.Event()
            gate.set()
            self.control[r["id"]] = (gate, r)

            def save():
                r["elapsed_ms"] = round((monotonic() - start) * 1000)
                if r["steps"] and (name := r["steps"][-1]["screenshot"]):
                    r["steps"][-1]["image_digest"] = sha256(
                        (self.folder(r) / name).read_bytes()
                    ).hexdigest()
                self.store.put("run", r)

            save()
            status, error = "success", ""
            try:
                duration = r["task"]["duration"]
                if r["persona"]["strategy"] == "quick":
                    duration = max(2, duration / 2)
                async with asyncio.timeout(duration):
                    cls = Explorer if r["task"].get("exploration") == "autonomous" else Agent
                    agent = cls(self.cfg, r, save, self.spend)
                    agent.gate = gate
                    await agent.execute(self.folder(r))
                    if r.get("review_required"):
                        status = "review"
            except asyncio.CancelledError:
                status, error = "cancelled", "Stopped by operator"
            except TimeoutError:
                status, error = "timeout", "Time limit exceeded"
            except Blocked as e:
                status, error = "failed", str(e)
            except Error:
                status, error = (
                    "failed",
                    "Browser unavailable or closed. Check Playwright installation, channel and sandbox",
                )
            except Exception as e:
                status, error = "failed", "Runner error · " + type(e).__name__
            finally:
                r["elapsed_ms"] = round((monotonic() - start) * 1000)
                if r["explain"] and status in {"success", "failed"} and r["steps"]:
                    remaining = duration - (monotonic() - start)
                    try:
                        async with asyncio.timeout(max(0, min(10, remaining))):
                            r["model_review"] = await explain_local(self.cfg, r)
                    except asyncio.CancelledError:
                        status, error = "cancelled", "Stopped by operator"
                    except Blocked as e:
                        r["review_error"] = str(e)
                    except Exception:
                        r["review_error"] = "No validated local explanation available"
                self.control.pop(r["id"], None)
                self.finish(r, status, error)

    def toggle(self, id, paused):
        if id not in self.control:
            raise HTTPException(409, "Run is not active")
        gate, r = self.control[id]
        if paused:
            gate.clear()
        else:
            gate.set()
        r["status"] = "paused" if paused else "running"
        return summary(self.store.put("run", r))

    def cancel(self, id):
        r = self.store.get("run", id)
        if id in self.jobs and r["status"] in {"running", "queued", "paused"}:
            self.jobs[id].cancel()
            if r["status"] == "queued":
                self.finish(r, "cancelled", "Cancelled before start")
            else:
                r["status"] = "cancelling"
                self.store.put("run", r)
        return summary(r)

    async def close(self):
        jobs = list(self.jobs.values())
        for id in list(self.jobs):
            self.cancel(id)
        await asyncio.gather(*jobs, return_exceptions=True)
