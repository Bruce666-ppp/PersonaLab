"""Manual opt-in read-only browser study. Run from the project root with PYTHONPATH=."""

from pathlib import Path
from test_api import client
from test_runs import launch, finish

CASES = {
    "HK-Explorer": "Find an art or design activity tomorrow afternoon under HK$150 and verify booking requirements.",
    "KneeUp": "Find Research Lab and enter 3D Laboratory. Identify research and features.",
    "Wan": "Find the PolyBand project details and locate Code or Play.",
}


def validate():
    with client(Path(".lab"), local="", budget=0, key="", ollama="", workers=2) as c:
        people = c.get("/api/personas").json()
        ids = [
            next(p["id"] for p in people if p["strategy"] == k)
            for k in ("direct", "inspect", "keyboard")
        ]
        for name, goal in CASES.items():
            domain = "bruce666-ppp.github.io"
            url = f"https://{domain}/{name}/"
            project = c.post("/api/projects", json={"url": url, "name": name}).json()
            task = c.post(
                "/api/tasks",
                json={
                    "project_id": project["id"],
                    "title": name + " · V2.1",
                    "url": url,
                    "allowed_domain": domain,
                    "description": goal,
                    "exploration": "autonomous",
                    "duration": 50,
                    "max_steps": 8,
                },
            ).json()
            paths = launch(c, {"task_id": task["id"], "persona_ids": ids})
            for path in paths:
                r = finish(c, path)
                print(
                    name,
                    r["persona"]["strategy"],
                    r["status"],
                    r["error"],
                    [s["action"] for s in r["steps"]],
                    sum(bool(s["screenshot"]) for s in r["steps"]),
                    flush=True,
                )
            folder = Path("reports") / ("validation-" + r["batch"][:8])
            folder.mkdir(parents=True, exist_ok=True)
            for fmt in ["json", "html", "csv", "pdf"]:
                resp = c.get(paths[0] + "/study." + fmt)
                resp.raise_for_status()
                (folder / (name + "." + fmt)).write_bytes(resp.content)
            print(folder, flush=True)


if __name__ == "__main__":
    validate()
