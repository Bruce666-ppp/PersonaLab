from fastapi.testclient import TestClient
from lab.app import create_app
from lab.config import Config


def client(root, **kw):
    return TestClient(
        create_app(Config(root=root, **kw)),
        base_url="http://127.0.0.1:8000",
        headers={"X-PersonaLab": "1"},
    )


def test_boot_save_and_reload(tmp_path):
    with client(tmp_path, local="") as c:
        assert c.get("/api/health").json()["status"] == "ready"
        assert (
            c.post(
                "/api/projects", json={"name": "Private", "url": "http://127.0.0.1:9012"}
            ).status_code
            == 422
        )
        url = "https://example.com"
        project = c.post("/api/projects", json={"name": "Example", "url": url}).json()
        task = {
            "title": "Open",
            "project_id": project["id"],
            "url": url,
            "allowed_domain": "example.com",
            "success": {"kind": "text", "value": "Example"},
        }
        assert (
            c.post("/api/tasks", json={**task, "allowed_domain": "elsewhere.org"}).status_code
            == 422
        )
        assert c.post("/api/tasks", json=task).status_code == 201
    with client(tmp_path) as c:
        assert c.get("/api/projects").json() == [project]
        assert c.get("/api/tasks").json()[0]["title"] == "Open"
