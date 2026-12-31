import asyncio
import re
from contextlib import asynccontextmanager
from urllib.parse import urlsplit
from playwright.async_api import async_playwright, Error, TimeoutError as CaptureTimeout
from .network import Gate, RISK, safe_path
from .policy import Blocked, origin

NAVIGATION = r"\b(search|find|next|back|previous|open|close|menu|filter|show|view|more|details|learn|explore|retry|expand|help|read|see)\b|搜索|下一页|返回|查看|菜单|更多|展开|重试|搜尋|探索|下一頁|選單|展開|重試|^(?:今天|明天|週末|周末|上午|下午|藝術展|艺术展|設計|设计|音樂|音楽|電影|博物館|展覽|工作坊)$"

SNAPSHOT = """() => {
 const visible=e=>e.getClientRects().length && getComputedStyle(e).visibility==='visible'
 const nodes=[...document.querySelectorAll('a,button,input,textarea,select,[role="button"],img,h1,h2,h3')].filter(visible).slice(0,80)
 const label=e=>(e.getAttribute('aria-label')||e.labels?.[0]?.innerText||e.innerText||e.alt||'').trim().slice(0,100)
 const warnings=[]
 if(!document.documentElement.lang) warnings.push('Missing document language')
 if(!document.title) warnings.push('Missing page title')
 for(const [i,e] of nodes.entries()){
   if(e.matches('img:not([alt])')) warnings.push('Missing alt attribute at node '+i)
   if(e.matches('button,input:not([type=hidden]),textarea,select,[role="button"]') && !label(e) && !e.hasAttribute('aria-labelledby')) warnings.push('Check control name at node '+i)
 }
 return {title:document.title.slice(0,160), text:(document.body?.innerText||'').slice(0,2400),
    headings:[...document.querySelectorAll("h1,h2,[role=heading]")].filter(visible).slice(0,24).map(e=>label(e)),
    sections:[...document.querySelectorAll("h1,h2,[role=heading]")].filter(e=>visible(e)&&e.getBoundingClientRect().top>=0&&e.getBoundingClientRect().top<innerHeight).slice(0,20).map(label),
    viewport:[innerWidth,innerHeight],
    boxes:nodes.map(e=>{const {x,y,width,height}=e.getBoundingClientRect();return [x,y,width,height].map(Math.round)}),
    focus:nodes.indexOf(document.activeElement), scroll:Math.round(scrollY),
    dialog:!!document.querySelector('dialog[open],[role=dialog]'),
    invalid:document.querySelectorAll('[aria-invalid=true],:user-invalid').length,
    nodes:nodes.map(e=>[e.localName,label(e)]),warnings:warnings.slice(0,20)}
}"""


def clean(text):
    text = re.sub(r"\b[\w.+-]+@[\w.-]+\.\w+\b", "[email]", text)
    return re.sub(
        r"(?i)(?:bearer\s+\S+|(?:password|cookie|secret|token|api[_-]?key)\s*[:=]\s*\S+|[\w-]{32,})",
        "[redacted]",
        text,
    )


class Browser:
    def __init__(self, page, gate, folder, shots):
        self.page, self.gate, self.folder, self.shots = page, gate, folder, shots

    def check_scope(self):
        if self.gate.error:
            raise Blocked(self.gate.error)
        if origin(self.page.url, self.gate.local) != self.gate.allowed:
            raise Blocked("Navigation outside project")
        safe_path(self.page.url)

    async def visit(self, url):
        navigation = asyncio.create_task(
            self.page.goto(url, wait_until="domcontentloaded", timeout=12000)
        )
        try:
            await asyncio.shield(navigation)
        except asyncio.CancelledError:
            await self.page.close()
            await asyncio.gather(navigation, return_exceptions=True)
            raise
        except Error:
            if self.gate.error:
                raise Blocked(self.gate.error) from None
            raise
        self.check_scope()

    def locator(self, target):
        if not target:
            raise Blocked("Missing target")
        if target.startswith(("#", ".")):
            if not re.fullmatch(r"[.#][\w-]{1,80}", target):
                raise Blocked("Only simple IDs or classes are allowed")
            return self.page.locator(target)
        return self.page.get_by_text(target, exact=True)

    async def matches(self, cond):
        if not cond:
            return False
        self.check_scope()
        if cond.kind == "path":
            return urlsplit(self.page.url).path == cond.value
        if cond.kind == "title":
            return cond.value in await self.page.title()
        if cond.kind == "visible":
            return await self.locator(cond.value).first.is_visible()
        return cond.value in await self.page.locator("body").inner_text()

    async def settle(self):
        # Sample across paints. Do not wait for unrelated streaming requests.
        old = None
        repeats = 0
        for _ in range(10):
            await asyncio.sleep(0.12)
            state = await self.page.evaluate(
                "()=>[location.href,document.title,document.readyState,scrollY,document.body?.scrollHeight,document.body?.innerText.slice(0,3200),document.images.length,Array.from(document.images).filter(i=>i.complete).length]"
            )
            repeats = repeats + 1 if old == state else 0
            if repeats >= 3 and state[2] == "complete":
                return True
            old = state
        return False

    async def observe(self):
        self.check_scope()
        data = await self.page.evaluate(SNAPSHOT)
        for key in ["headings", "sections"]:
            data[key] = [clean(x) for x in data[key]]
        frag = urlsplit(self.page.url).fragment
        data.update(
            hash=clean(frag) if re.fullmatch(r"[a-zA-Z0-9_/-]{0,80}", frag) else "",
            restricted=dict(self.gate.categories),
        )
        data["text"] = clean(data["text"])
        data["title"] = clean(data["title"])
        data["nodes"] = [[tag, clean(label)] for tag, label in data["nodes"]]
        data.update(url=clean(self.page.url.split("?")[0].split("#")[0]), blocked=self.gate.blocked)
        return data

    async def capture(self, step, *, vision=False):
        if not self.shots and not vision:
            return None
        initial_url = self.page.url
        # Cold starts can delay font loading. Only retry capture, never replay input.
        for attempt in range(2):
            self.check_scope()
            if self.page.url != initial_url:
                raise Blocked("Page changed before capture")
            try:
                raw = await self.page.screenshot(
                    type="jpeg",
                    quality=65,
                    timeout=4500,
                    animations="disabled",
                    mask_color="#d3e6e3",
                    mask=[self.page.locator("input, textarea, [contenteditable]")],
                )
                break
            except CaptureTimeout:
                if attempt:
                    raise
        self.check_scope()
        if self.page.url != initial_url:
            raise Blocked("Page changed during capture")
        if len(raw) > 600_000:
            return None
        if vision:
            return raw
        name = f"{step}.jpg"
        (self.folder / name).write_bytes(raw)
        return name

    async def act(self, action, authorized=False, node=None):
        self.check_scope()
        kind, target, value = action.kind, action.target, action.value
        if kind in {"click", "fill", "select", "navigate"}:
            if node is None:
                loc = self.locator(target)
                await loc.wait_for(state="visible", timeout=1200)
                # Keep the validated node handle through dispatch. A selector can be retargeted.
                node = await loc.element_handle(timeout=1200)
                if not node or await loc.count() != 1:
                    raise Blocked("Choose a unique visible control")
            info = await node.evaluate("""e=>{
              const b=e.closest('button,a,input,textarea,[role=button]')||e
              return {visibleLabel:(b.innerText||b.getAttribute('aria-label')||'').trim(),tag:b.localName,type:b.type||'', href:b.href||'',form:!!b.form,
                danger:b.hasAttribute('download')||!!b.target||!!b.closest('[contenteditable]'),
                label:[b.innerText,b.id,b.name,b.className,b.getAttribute('aria-label'),b.placeholder,b.autocomplete,b.getAttribute('onclick')].join(' ').slice(0,2000)}
            }""")
            if info["danger"] or RISK.search(info["label"] + " " + target):
                raise Blocked("Risky control blocked")
            if kind == "select":
                if info["tag"] != "select" or info["form"] or RISK.search(value):
                    raise Blocked("Unsafe selection")
                await node.select_option(label=value)
            elif kind == "fill":
                if (
                    not authorized
                    or value not in {"Atlas", "PersonaLab Test", "demo@example.invalid"}
                    or info["tag"] not in ("input", "textarea")
                    or info["type"] not in ("text", "search", "textarea")
                ):
                    raise Blocked("Only authorized fictional text in plain fields is allowed")
                await node.fill(value)
            else:
                if info["tag"] == "a":
                    if origin(info["href"], self.gate.local) != self.gate.allowed:
                        raise Blocked("Cross-origin link blocked")
                    safe_path(info["href"])
                elif (
                    info["tag"] != "button"
                    or (info["form"] and info["type"] != "button")
                    or not re.search(
                        NAVIGATION,
                        info["visibleLabel"],
                        re.I,
                    )
                ):
                    raise Blocked("Only navigation and search controls are allowed")
                await node.click()
        elif kind == "key":
            if value not in ("Tab", "ArrowDown", "ArrowUp", "Escape"):
                raise Blocked("Key blocked")
            await self.page.keyboard.press(value)
        elif kind == "scroll":
            await self.page.mouse.wheel(0, 540)
        elif kind == "wait":
            if not target.startswith("/") or target.startswith("//") or "*" in target:
                raise Blocked("Use a site-relative path")
            await self.page.wait_for_url(
                self.gate.allowed + target, timeout=3000, wait_until="domcontentloaded"
            )
        elif kind == "check":
            await self.page.get_by_text(target, exact=False).first.wait_for(
                state="visible", timeout=1800
            )
        elif kind != "inspect":
            raise Blocked("Action not allowed")
        await asyncio.sleep(0.12)
        self.check_scope()


@asynccontextmanager
async def driver():
    # Cancellation can arrive while the Playwright pipe is still being created.
    start = asyncio.create_task(async_playwright().start())
    try:
        yield await asyncio.shield(start)
    finally:
        pw = await start
        await pw.stop()


@asynccontextmanager
async def session(cfg, task, folder, shots=True, trace=False, language="en-US"):
    gate = Gate(task.url, cfg.local)
    folder.mkdir(exist_ok=True, parents=True)
    async with driver() as pw:
        browser = await pw.chromium.launch(
            channel=cfg.channel,
            headless=True,
            chromium_sandbox=True,
            args=[
                "--disable-background-networking",
                "--disable-quic",
                "--force-webrtc-ip-handling-policy=disable_non_proxied_udp",
                "--host-resolver-rules=MAP * ~NOTFOUND",
                "--proxy-server=http://127.0.0.1:9",
                "--proxy-bypass-list=<-loopback>",
            ],
        )
        try:
            ctx = await browser.new_context(
                accept_downloads=False,
                service_workers="block",
                locale=language,
                viewport=dict(
                    zip(
                        ("width", "height"),
                        map(int, getattr(task, "viewport", "1280x800").split("x")),
                    )
                ),
            )
            await ctx.route("**/*", gate.handle)
            await ctx.route_web_socket("**/*", lambda ws: ws.close())
            page = await ctx.new_page()
            page.set_default_timeout(3000)
            ctx.on("page", lambda popup: popup.close())
            page.on("download", lambda item: item.cancel())
            if trace:
                await ctx.tracing.start(screenshots=False, snapshots=False, sources=False)
            try:
                yield Browser(page, gate, folder, shots)
            finally:
                if trace:
                    await ctx.tracing.stop(path=folder / "trace.zip")
                await ctx.close()
        finally:
            await browser.close()
