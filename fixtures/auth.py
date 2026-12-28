from __future__ import annotations

import json
import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from playwright.sync_api import BrowserContext, Error as PlaywrightError, Page

from common.browser import close_page, create_page, save_storage_state
from common.logger import logger
from common.settings import Settings

__all__ = [
    "auth_state_path",
    "authenticated_context",
    "authenticated_page",
    "save_storage_state",
]


@pytest.fixture(scope="session")
def auth_state_path(settings: Settings) -> Path:
    return settings.auth_state


def _validate_auth_file(path: Path, *, explicit: bool) -> None:
    if not path.is_file():
        message = (
            f"未找到登录存储状态文件：{path}。请先通过真实登录生成 storage_state，"
            "或将 UI_AUTH_STATE 指向已有文件。"
        )
        if explicit:
            pytest.fail(f"UI_AUTH_STATE 已显式配置，但{message}")
        pytest.skip(message)
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        pytest.fail(f"登录存储状态文件不可读取或不是有效 JSON：{path}（{exc}）")
    if not isinstance(payload, dict) or not ("cookies" in payload or "origins" in payload):
        pytest.fail(
            f"登录存储状态文件缺少 cookies/origins 字段：{path}。"
            "请使用 BrowserContext.storage_state() 重新生成。"
        )


@pytest.fixture
def authenticated_context(
    context_factory,
    auth_state_path: Path,
) -> BrowserContext:
    explicit = bool(os.getenv("UI_AUTH_STATE", "").strip())
    _validate_auth_file(auth_state_path, explicit=explicit)
    logger.info("使用登录存储状态：{}", auth_state_path)
    try:
        return context_factory(storage_state=auth_state_path)
    except PlaywrightError as exc:
        pytest.fail(f"无法使用登录存储状态创建上下文：{exc}")


@pytest.fixture
def authenticated_page(
    authenticated_context: BrowserContext,
    _page_registry: list[Page],
) -> Iterator[Page]:
    page_instance = create_page(authenticated_context)
    _page_registry.append(page_instance)
    try:
        yield page_instance
    finally:
        close_page(page_instance)
