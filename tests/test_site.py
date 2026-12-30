from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright, expect
from lab.config import Config
from test_ui import capture


class Pages(SimpleHTTPRequestHandler):
    def do_GET(self):
        if not self.path.startswith("/PersonaLab/"):
            self.send_error(404)
            return
        self.path = self.path[len("/PersonaLab") :]
        super().do_GET()


def test_static_site_on_project_path():
    directory = Path("web/pages-dist")
    assert (directory / "index.html").exists(), (
        "Build the site with npm --prefix web run build:pages first"
    )
    handler = partial(Pages, directory=str(directory))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        t = Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(channel=Config().channel, chromium_sandbox=True)
                page = browser.new_page(viewport={"width": 1440, "height": 950})
                requests = []
                page.on("request", lambda request: requests.append(request.url))
                url = "http://127.0.0.1:" + str(server.server_port) + "/PersonaLab/"
                page.goto(url)
                expect(page.get_by_text("Sample data", exact=True)).to_be_visible()
                capture(page, "landing")
                page.get_by_role("button", name="Time-Constrained User").click()
                expect(page.get_by_text("Timed out", exact=True)).to_be_visible()
                page.set_viewport_size({"width": 375, "height": 812})
                capture(page, "landing-mobile")
                page.get_by_role("link", name="Run locally").click()
                expect(page).to_have_url(url + "#install")
                assert all(u.startswith(url) and "/api/" not in urlsplit(u).path for u in requests)
                browser.close()
        finally:
            server.shutdown()
            t.join()
