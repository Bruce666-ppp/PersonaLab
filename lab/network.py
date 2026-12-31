"""The browser has no direct HTTP egress. Service each routed GET via a pinned socket."""

import asyncio
import http.client
import socket
import ssl
from urllib.parse import urlsplit, urljoin, unquote
import re
from playwright.async_api import Error

from .policy import Blocked, origin, public

RISK = re.compile(
    r"(?:pay(?:ment)?|checkout|purchase|order|buy|transfer|delete|remove|logout|sign[\s_-]*(?:up|in|out)|log[\s_-]*in|subscribe|post[\s_-]*comment|publish|submit|register|send|download|upload|confirm|save|password|token|auth|secret|api[_-]?key|credential|sessionid|billing|message|comment|reset|destroy|unsubscribe|donate|charge|invite|cancel[\s_-]*order|add.to.cart|revoke|disable|approve|accept|reject|commit|create.account|book.now|place.order|購買|轉帳|傳送|發送|發佈|發布|登入|註冊|刪除|登出|下載|上傳|評論|確認|訂閱|下單|儲存|密碼|支付|付款|购买|转账|发送|提交|发布|登录|注册|删除|注销|下载|上传|评论|确认|订阅|下单|保存|密码)",
    re.I,
)
CSP = (
    "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; connect-src 'self'; object-src 'none'; worker-src 'none'; "
    "frame-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)


def safe_path(url):
    parsed = urlsplit(url)
    path = parsed.path + "?" + parsed.query + "#" + parsed.fragment
    for _ in range(3):
        path = unquote(path)
    if (
        RISK.search(path)
        or re.search(
            r"(?i)([?&#](key|pwd|signature|sig|session|code|jwt|access|email)=|[\w.+-]+@[\w.-]+\.\w+)",
            path,
        )
        or any(c in path for c in ("\r", "\n", "\\", "\x00"))
    ):
        raise Blocked("Sensitive or unsafe URL blocked")


def resolve(host, port, local):
    answers = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    if not answers:
        raise Blocked("No DNS answer")
    for *_, address in answers:
        if local and address[0] != "127.0.0.1":
            raise Blocked("Unexpected local address")
        if not local:
            public(address[0])
    return sorted(answers, key=lambda a: a[0] != socket.AF_INET)[0]


def fetch(url, allowed, local):
    if origin(url, local) != allowed:
        raise Blocked("Cross-origin request blocked")
    safe_path(url)
    u = urlsplit(url)
    port = u.port or (443 if u.scheme == "https" else 80)
    family, kind, proto, _, addr = resolve(
        u.hostname, port, allowed == local and u.hostname == "127.0.0.1"
    )
    conn = http.client.HTTPConnection(u.hostname, port, timeout=5)
    with socket.socket(family, kind, proto) as sock:
        sock.settimeout(5)
        sock.connect(addr)
        conn.sock = (
            ssl.create_default_context().wrap_socket(sock, server_hostname=u.hostname)
            if u.scheme == "https"
            else sock
        )
        try:
            path = (u.path or "/") + ("?" + u.query if u.query else "")
            conn.request(
                "GET",
                path,
                headers={
                    "Host": u.netloc,
                    "User-Agent": "PersonaLab/1.0",
                    "Connection": "close",
                    "Accept-Encoding": "identity",
                },
            )
            with conn.getresponse() as r:
                if 300 <= r.status < 400:
                    target = urljoin(url, r.getheader("location", ""))
                    try:
                        dest = origin(target, local)
                    except Blocked as reason:
                        raise Blocked(f"Unsafe redirect blocked. {reason}") from None
                    if dest != allowed:
                        raise Blocked("Cross-origin redirect blocked")
                    raise Blocked("Redirect blocked. Use the final URL")
                mime = r.getheader("content-type", "").split(";")[0].lower().strip()
                if r.getheader("content-disposition") or mime not in {
                    "text/html",
                    "text/plain",
                    "text/css",
                    "text/javascript",
                    "application/javascript",
                    "application/json",
                    "image/svg+xml",
                    "image/webp",
                    "image/jpeg",
                    "image/png",
                    "image/gif",
                    "image/x-icon",
                    "font/woff",
                    "font/woff2",
                    "image/avif",
                    "application/manifest+json",
                }:
                    raise Blocked("Download or unsupported response blocked")
                if r.getheader("content-encoding", "identity") != "identity":
                    raise Blocked("Server ignored identity encoding")
                body = r.read(2_000_001)
                if len(body) > 2_000_000:
                    raise Blocked("Response too large")
                headers = {
                    "content-type": r.getheader("content-type"),
                    "content-security-policy": CSP,
                    "referrer-policy": "no-referrer",
                    "x-content-type-options": "nosniff",
                }
                return {"status": r.status, "headers": headers, "body": body}
        finally:
            conn.close()


class Gate:
    def __init__(self, url, local):
        self.allowed = origin(url, local)
        safe_path(url)
        self.local = local
        self.error = ""
        self.count = self.size = self.blocked = 0
        self.categories = {}
        self.slots = asyncio.Semaphore(5)

    async def handle(self, route):
        req = route.request
        try:
            self.count += 1
            if req.method != "GET" or self.count > 120 or self.size > 16_000_000:
                raise Blocked("Request method or limit blocked")
            async with self.slots:
                response = await asyncio.to_thread(fetch, req.url, self.allowed, self.local)
                self.size += len(response["body"])
                if req.is_navigation_request() and response["status"] >= 400:
                    raise Blocked(f"HTTP {response['status']}")
                if self.size > 16_000_000:
                    raise Blocked("Session network cap reached")
                await route.fulfill(**response)
                return
        except Error:
            return
        except Exception as e:
            self.blocked += 1
            kind = getattr(req, "resource_type", "unknown")
            self.categories[kind] = self.categories.get(kind, 0) + 1
            if req.is_navigation_request():
                self.error = (
                    str(e) if isinstance(e, Blocked) else "Target unavailable or TLS/DNS error"
                )
            try:
                await route.abort("blockedbyclient")
            except Error:
                pass
