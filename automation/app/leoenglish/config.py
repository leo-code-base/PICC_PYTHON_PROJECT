from __future__ import annotations

import configparser
import os
from dataclasses import dataclass
from pathlib import Path


DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "config" / "leoenglish.ini"


@dataclass(frozen=True)
class LeoEnglishConfig:
    protocol: str
    host: str
    port: str
    base_path: str
    connect_timeout: float
    read_timeout: float
    follow_redirects: bool
    username: str
    password: str
    admin_username: str
    admin_password: str

    @property
    def base_url(self) -> str:
        host = self.host.strip().rstrip("/")
        path = self.base_path.strip()
        if path and not path.startswith("/"):
            path = "/" + path
        if self.port:
            return f"{self.protocol}://{host}:{self.port}{path}"
        return f"{self.protocol}://{host}{path}"

    @property
    def timeout(self) -> tuple[float, float]:
        return self.connect_timeout, self.read_timeout


def _bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    return str(value).strip().lower() in {"1", "true", "yes", "y", "on"}


def load_config(path: str | os.PathLike[str] | None = None) -> LeoEnglishConfig:
    config_path = Path(path or os.environ.get("LEOENGLISH_TEST_CONFIG") or DEFAULT_CONFIG)
    parser = configparser.ConfigParser()
    parser.read(config_path, encoding="utf-8")

    return LeoEnglishConfig(
        protocol=parser.get("server", "protocol", fallback="http"),
        host=parser.get("server", "host", fallback="127.0.0.1"),
        port=parser.get("server", "port", fallback="8000"),
        base_path=parser.get("server", "base_path", fallback=""),
        connect_timeout=parser.getfloat("http", "connect_timeout", fallback=5.0),
        read_timeout=parser.getfloat("http", "read_timeout", fallback=20.0),
        follow_redirects=_bool(parser.get("http", "follow_redirects", fallback="false")),
        username=os.environ.get("LEOENGLISH_USERNAME", parser.get("account", "username", fallback="")),
        password=os.environ.get("LEOENGLISH_PASSWORD", parser.get("account", "password", fallback="")),
        admin_username=os.environ.get("LEOENGLISH_ADMIN_USER", parser.get("admin", "username", fallback="admin")),
        admin_password=os.environ.get("LEOENGLISH_ADMIN_PASSWORD", parser.get("admin", "password", fallback="admin123")),
    )

