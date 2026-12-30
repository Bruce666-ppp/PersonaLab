import os
from dataclasses import dataclass, field
from pathlib import Path


def number(name, default, low, high):
    return max(low, min(high, int(os.getenv("LAB_" + name, default))))


@dataclass
class Config:
    mock_transport: bool = False
    demo: bool = field(default_factory=lambda: os.getenv("LAB_FIXTURE") == "1")
    root: Path = field(default_factory=lambda: Path(os.getenv("LAB_DATA", ".lab")))
    local: str = field(default_factory=lambda: os.getenv("LAB_LOOPBACK", "").rstrip("/"))
    workers: int = field(default_factory=lambda: number("WORKERS", 2, 1, 4))
    channel: str | None = field(default_factory=lambda: os.getenv("LAB_BROWSER") or None)
    retention: int = field(default_factory=lambda: number("RETENTION_DAYS", 0, 0, 365))
    ollama: str = field(default_factory=lambda: os.getenv("LAB_OLLAMA_MODEL", ""))
    vision: bool = field(default_factory=lambda: os.getenv("LAB_VISION") == "1")
    endpoint: str = field(default_factory=lambda: os.getenv("LAB_API_ENDPOINT", ""))
    model: str = field(default_factory=lambda: os.getenv("LAB_API_MODEL", ""))
    key: str = field(default_factory=lambda: os.getenv("LAB_API_KEY", ""), repr=False)
    budget: int = field(default_factory=lambda: number("API_CALLS", 0, 0, 100))

    tokens: int = 160
    timeout: int = 15
    temperature: float = 0

    @property
    def external(self):
        return bool(
            self.endpoint.startswith("https://") and self.model and self.key and self.budget
        )
