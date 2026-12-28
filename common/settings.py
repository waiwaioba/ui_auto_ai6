from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

from common.paths import DEFAULT_AUTH_STATE, ROOT_DIR

VALID_LOG_LEVELS = {
    "TRACE",
    "DEBUG",
    "INFO",
    "SUCCESS",
    "WARNING",
    "ERROR",
    "CRITICAL",
}


class ConfigurationError(ValueError):
    """Raised when a UI_* environment variable is invalid."""


def _read(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name)
    if value is None:
        return default
    value = value.strip()
    return value if value else default


def _parse_bool(name: str, default: bool) -> bool:
    raw = _read(name)
    if raw is None:
        return default
    normalized = raw.lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ConfigurationError(
        f"{name} 必须是 true/false（也接受 1/0、yes/no、on/off），当前为 {raw!r}。"
    )


def _parse_int(name: str, default: int, *, allow_zero: bool) -> int:
    raw = _read(name, str(default))
    try:
        value = int(raw or "")
    except ValueError as exc:
        raise ConfigurationError(f"{name} 必须是整数，当前为 {raw!r}。") from exc
    minimum = 0 if allow_zero else 1
    if value < minimum:
        requirement = "大于等于 0" if allow_zero else "大于 0"
        raise ConfigurationError(f"{name} 必须{requirement}，当前为 {value}。")
    return value


def _read_base_url() -> str | None:
    raw = _read("UI_BASE_URL")
    if raw is None:
        return None
    parsed = urlparse(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ConfigurationError(
            "UI_BASE_URL 必须是完整的 http(s) 地址，例如 https://example.test。"
        )
    return raw.rstrip("/")


def _read_auth_state_path() -> Path:
    raw = _read("UI_AUTH_STATE")
    if raw is None:
        return DEFAULT_AUTH_STATE
    path = Path(raw).expanduser()
    if not path.is_absolute():
        path = ROOT_DIR / path
    return path.resolve()


@dataclass(frozen=True, slots=True)
class Settings:
    base_url: str | None
    headless: bool
    timeout_ms: int
    navigation_timeout_ms: int
    slow_mo_ms: int
    auth_state: Path
    log_level: str
    browser_name: str = "chromium"

    @classmethod
    def from_env(cls) -> "Settings":
        log_level = (_read("UI_LOG_LEVEL", "INFO") or "INFO").upper()
        if log_level not in VALID_LOG_LEVELS:
            allowed = ", ".join(sorted(VALID_LOG_LEVELS))
            raise ConfigurationError(
                f"UI_LOG_LEVEL 必须是以下值之一：{allowed}；当前为 {log_level!r}。"
            )
        return cls(
            base_url=_read_base_url(),
            headless=_parse_bool("UI_HEADLESS", False),
            timeout_ms=_parse_int("UI_TIMEOUT_MS", 10_000, allow_zero=False),
            navigation_timeout_ms=_parse_int(
                "UI_NAVIGATION_TIMEOUT_MS", 30_000, allow_zero=False
            ),
            slow_mo_ms=_parse_int("UI_SLOW_MO", 0, allow_zero=True),
            auth_state=_read_auth_state_path(),
            log_level=log_level,
        )
