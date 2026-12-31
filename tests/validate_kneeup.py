"""Opt-in manual benchmark against the owner's public site. Run with PYTHONPATH=."""

from pathlib import Path
from test_api import client
from test_runs import launch, finish

SITE = "https://bruce666-ppp.github.io/KneeUp/"
GOAL = "Find and open the Research Lab section of the KneeUp website."


def validate():
    with client(Path(".lab"), local="", key="", budget=0, ollama="") as c:
        people = c.get("/api/personas").json()
        ids = [
            next(p["id"] for p in people if p["name"] == name)
            for name in ("Older Beginner", "Digital Native", "Time-Constrained User")
        ]
        project = c.post("/api/projects", json=dict(name="KneeUp navigation", url=SITE)).json()
        for case in ("blank", "text", "path"):
            task = c.post(
                "/api/tasks",
                json=dict(
                    project_id=project["id"],
                    title="KneeUp V2.2 · " + case,
                    description=GOAL,
                    url=SITE,
                    allowed_domain="bruce666-ppp.github.io",
                    exploration="autonomous",
                    language="zh-CN" if case == "path" else "en",
                    success=None if case == "blank" else dict(kind="text", value="Research Lab"),
                    requirements=[
                        dict(kind="path", value="/KneeUp/lab/"),
                        dict(kind="title", value="Research Lab"),
                    ]
                    if case == "path"
                    else [],
                ),
            ).json()
            urls = launch(c, dict(task_id=task["id"], persona_ids=ids))
            for url in urls:
                r = finish(c, url)
                print(
                    case,
                    r["persona"]["name"],
                    r["status"],
                    r["elapsed_ms"],
                    [
                        (s["action"], s["target"], s["checks"].get("success"), s["screenshot"])
                        for s in r["steps"]
                    ],
                    r["error"],
                    flush=True,
                )
            folder = Path("reports") / ("kneeup22-" + case + "-" + r["batch"][:8])
            folder.mkdir()
            for ext in ["json", "csv", "html", "pdf"]:
                response = c.get(urls[0] + "/study." + ext)
                response.raise_for_status()
                (folder / ("KneeUp." + ext)).write_bytes(response.content)
            print(folder, flush=True)


if __name__ == "__main__":
    validate()
