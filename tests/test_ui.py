"""Production client against a real ASGI socket and the isolated fixture."""

import asyncio
import os
from pathlib import Path
import socket
from threading import Thread
from time import monotonic, sleep

import pytest
import uvicorn
from playwright.sync_api import sync_playwright, expect
from lab.app import create_app
from lab.config import Config


@pytest.fixture
def ui(tmp_path, site):
    assert Path("web/dist/index.html").exists(), (
        "Build the application with npm --prefix web run build first"
    )
    cfg = Config(root=tmp_path, local=site, demo=True, key="", budget=0, ollama="")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(
            uvicorn.Config(create_app(cfg), log_level="error", proxy_headers=False)
        )
        t = Thread(target=lambda: asyncio.run(server.serve(sockets=[sock])), daemon=True)
        t.start()
        try:
            limit = monotonic() + 8
            while not server.started:
                assert monotonic() < limit
                sleep(0.05)
            with sync_playwright() as pw:
                browser = pw.chromium.launch(channel=cfg.channel, chromium_sandbox=True)
                page = browser.new_page(viewport={"width": 1440, "height": 970})
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.set_default_timeout(7000)
                page.goto("http://127.0.0.1:" + str(sock.getsockname()[1]) + "?classic")
                yield page
                browser.close()
                assert not errors
        finally:
            server.should_exit = True
            t.join(10)


def capture(page, name):
    if dest := os.environ.get("LAB_TEST_PREVIEWS"):
        page.screenshot(path=Path(dest) / (name + ".png"))
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")


def test_ui_demo_and_replay(ui):
    def button(name):
        return ui.get_by_role("button", name=name, exact=True)

    button("运行本地示例").wait_for()
    capture(ui, "dashboard")
    button("运行本地示例").click()
    button("开始测试").click()
    expect(ui.get_by_text("成功", exact=True)).to_be_visible(timeout=45000)
    expect(ui.locator("img.shot")).to_have_count(4)
    capture(ui, "report")
    with ui.expect_download() as file:
        ui.get_by_text("JSON", exact=True).click()
    assert file.value.suggested_filename.endswith(".json")
    first_image = ui.locator("img.shot").first.get_attribute("src")
    button("重新运行").click()
    with ui.expect_response(
        lambda response: response.url.endswith("/api/runs") and response.request.method == "POST"
    ) as replay:
        button("开始测试").click()
    second_id = replay.value.json()[0]["id"]
    assert second_id not in first_image
    # The previous success badge can still be visible while the POST is pending.
    expect(ui.locator(f'img.shot[src*="{second_id}"]').first).to_be_visible(timeout=45000)
    expect(ui.get_by_text("成功", exact=True)).to_be_visible(timeout=45000)
    expect(ui.get_by_text("当前画像与模式共", exact=False)).to_be_visible()
    button("工作概览").click()
    button("切换主题").click()
    ui.set_viewport_size({"width": 390, "height": 844})
    expect(ui.locator("html")).to_have_attribute("data-theme", "dark")
    capture(ui, "mobile")
    button("打开导航").click()
    button("测试报告").click()
    expect(ui.get_by_text("近七天运行趋势")).to_be_visible()
    capture(ui, "trends")


def test_manual_project_task_and_persona(ui, site):
    def button(name):
        return ui.get_by_role("button", name=name, exact=True).first

    button("新建项目").click()
    ui.get_by_label("项目名称").fill("Study")
    ui.get_by_label("目标网址").fill("http://127.0.0.1:1")
    button("创建项目").click()
    expect(ui.get_by_role("alert")).to_be_visible()
    ui.get_by_label("目标网址").fill(site)
    button("创建项目").click()
    button("新建任务").click()
    ui.get_by_label("任务名称").fill("Trail lookup")
    ui.get_by_label("任务描述").fill("Open a route")
    for i, (action, target) in enumerate(
        [("fill", "#query"), ("click", "Search"), ("click", "Open Atlas")], 1
    ):
        button("添加步骤").click()
        ui.get_by_label(f"操作 {i}").select_option(action)
        ui.get_by_label(f"目标 {i}").fill(target)
    ui.get_by_label("我授权", exact=False).check()
    ui.get_by_label("成功条件", exact=True).fill("Atlas trail")
    ui.set_viewport_size({"width": 375, "height": 812})
    capture(ui, "task")
    assert ui.locator("dialog").evaluate("el=>el.scrollWidth<=el.clientWidth")
    button("保存任务").click()
    ui.set_viewport_size({"width": 1280, "height": 860})
    button("运行任务").click()
    button("开始测试").click()
    expect(ui.get_by_text("成功", exact=True)).to_be_visible(timeout=40000)
    button("用户画像").click()
    button("新建画像").click()
    ui.get_by_label("画像名称").fill("Custom Reader")
    button("保存画像").click()
    expect(ui.get_by_text("Custom Reader", exact=True)).to_be_visible()
    ui.reload()
    expect(ui.get_by_text("Trail lookup", exact=True)).to_be_visible()


def test_research_workspace(ui):
    ui.goto(ui.url.split("?")[0])

    def button(label):
        return ui.get_by_role("button", name=label, exact=True).first

    def preview(name):
        if folder := os.environ.get("LAB_V2_PREVIEWS"):
            ui.screenshot(path=Path(folder) / (name + ".png"), full_page=True)
        assert ui.evaluate("document.documentElement.scrollWidth<=innerWidth")

    ui.get_by_role("button", name="Design a test").wait_for()
    preview("03-overview")
    ui.get_by_label("Language", exact=True).select_option("1")
    button("画像库").click()
    ui.get_by_label("Language", exact=True).select_option("2")
    button("人物誌庫").wait_for()
    ui.get_by_label("Language", exact=True).select_option("0")
    button("Edit").wait_for()
    preview("05-personas")
    button("Quick Start").click()
    preview("quick-start")
    button("New Test").click()
    button("KneeUp · Research Lab").click()
    expect(ui.get_by_label("Exact destination path")).to_have_value("/KneeUp/lab/")
    preview("kneeup-template")
    ui.get_by_label("Language", exact=True).select_option("1")
    button("新手入门").click()
    expect(ui.get_by_text("第一次真实测试")).to_be_visible()
    ui.get_by_label("Language", exact=True).select_option("0")
    button("Experiment Lab").click()
    expect(ui.get_by_text("Maximum model requests", exact=False)).to_be_visible()
    button("Settings").click()
    ui.get_by_text("Model Diagnostics", exact=True).wait_for(timeout=15000)
    button("Apply settings").wait_for(timeout=15000)
    preview("08-settings")
    button("New Test").click()
    ui.get_by_text("Load offline example", exact=False).click()
    ui.get_by_label("Allow fictional input", exact=False).check()
    button("Older Beginner").click()
    preview("04-new-test")
    ui.set_viewport_size({"width": 390, "height": 844})
    preview("04-mobile")
    ui.set_viewport_size({"width": 1440, "height": 980})
    button("Start test").click()
    ui.locator(".study img").first.wait_for(timeout=30000)
    preview("06-live")
    ui.get_by_text("Persona comparison", exact=True).wait_for(timeout=45000)
    ui.get_by_role("link", name="CSV").wait_for(timeout=45000)
    expect(ui.locator(".study img")).to_have_count(4)
    button("Reports").click()
    ui.locator(".records button").first.click()
    ui.get_by_role("link", name="HTML").wait_for()
    preview("07-report")
    with ui.expect_download() as file:
        ui.get_by_role("link", name="CSV").click()
    assert file.value.suggested_filename.endswith(".csv")
    ui.reload()
    expect(ui.locator(".records button")).to_have_count(2)
