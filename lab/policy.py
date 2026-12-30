import ipaddress
import re
from urllib.parse import urlsplit


class Blocked(ValueError):
    pass


def public(host):
    ip = ipaddress.ip_address(host)
    if (
        not ip.is_global
        or str(ip) == "168.63.129.16"
        or ip in ipaddress.ip_network("64:ff9b::/96")
        or ip.is_multicast
        or ip.is_reserved
        or getattr(ip, "ipv4_mapped", None)
        or getattr(ip, "sixtofour", None)
        or getattr(ip, "teredo", None)
    ):
        raise Blocked("Non-public address blocked")


def origin(url, local=""):
    try:
        u = urlsplit(url)
        host = u.hostname or ""
        port = u.port
        if (
            not host
            or u.scheme not in ("http", "https")
            or u.username is not None
            or re.search(r"[\s\\\x00-\x1f\x7f]", url)
            or not url.isascii()
        ):
            raise Blocked("Use an absolute ASCII HTTP(S) URL without credentials")
        if (
            not re.fullmatch(r"[a-z0-9.-]+", host)
            or host.endswith(".")
            or ".." in host
            or port == 0
        ):
            raise Blocked("Invalid host or port")
        base = f"{u.scheme}://{host}" + (
            f":{port}" if port and port != (443 if u.scheme == "https" else 80) else ""
        )
        if host == "127.0.0.1" and port == 8000:
            raise Blocked("The control plane cannot be a test target")
        if host == "127.0.0.1" and base == local and port:
            return base
        if port and port not in (80, 443):
            raise Blocked("Use a standard port or enable the exact development origin")
        if re.fullmatch(r"[\d.]+", host):
            public(host)
        elif (
            "." not in host
            or host.split(".")[-1] in {"localhost", "internal", "local", "lan", "home", "test"}
            or not host.split(".")[-1].isalpha()
        ):
            raise Blocked("Public host required. Local development is off by default")
        return base
    except Blocked:
        raise
    except ValueError:
        raise Blocked("Malformed URL") from None
