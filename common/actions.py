from __future__ import annotations

from playwright.sync_api import Locator

from common.logger import logger


def _label(description: str | None) -> str:
    return description or "目标元素"


class UIActions:
    """Low-level, app-agnostic Playwright operations with automatic waiting."""

    def click(self, locator: Locator, *, description: str | None = None) -> None:
        logger.info("点击：{}", _label(description))
        locator.click()

    def hover(self, locator: Locator, *, description: str | None = None) -> None:
        logger.info("悬停：{}", _label(description))
        locator.hover()

    def fill(
        self,
        locator: Locator,
        value: str,
        *,
        description: str | None = None,
    ) -> None:
        # Never log the value: it may be a password, token or personal data.
        logger.info("填写：{}", _label(description))
        locator.fill(value)

    def press(
        self,
        locator: Locator,
        key: str,
        *,
        description: str | None = None,
    ) -> None:
        logger.info("按键 {}：{}", key, _label(description))
        locator.press(key)

    def select_option(
        self,
        locator: Locator,
        value: str | list[str],
        *,
        description: str | None = None,
    ) -> None:
        logger.info("选择：{}", _label(description))
        locator.select_option(value=value)

    def check(self, locator: Locator, *, description: str | None = None) -> None:
        logger.info("勾选：{}", _label(description))
        locator.check()

    def uncheck(self, locator: Locator, *, description: str | None = None) -> None:
        logger.info("取消勾选：{}", _label(description))
        locator.uncheck()

    def get_text(self, locator: Locator, *, description: str | None = None) -> str:
        text = locator.inner_text()
        logger.info("读取文本：{}", _label(description))
        return text
