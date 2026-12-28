from __future__ import annotations

from pathlib import Path
from typing import Literal
from urllib.parse import urljoin, urlparse

from playwright.sync_api import Page, Response

from common.actions import UIActions
from common.logger import logger
from common.screenshots import capture_screenshot
from common.settings import ConfigurationError

LoadState = Literal["commit", "domcontentloaded", "load", "networkidle"]


class BasePage:
    """Shared POM behavior; concrete selectors and flows live in subclasses."""

    def __init__(self, page: Page, *, base_url: str | None = None) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/") if base_url else None
        self.actions = UIActions()
        self.logger = logger

    @property
    def current_url(self) -> str:
        return self.page.url

    def title(self) -> str:
        return self.page.title()

    def _resolve_url(self, url: str) -> str:
        if urlparse(url).scheme:
            return url
        if not self.base_url:
            raise ConfigurationError(
                "未配置 UI_BASE_URL 或 --base-url，无法打开相对地址："
                f"{url!r}。请先配置目标地址，或传入完整的 http(s) URL。"
            )
        return urljoin(f"{self.base_url}/", url.lstrip("/"))

    def goto(self, url: str, *, wait_until: LoadState = "domcontentloaded") -> Response | None:
        target = self._resolve_url(url)
        self.logger.info("打开页面：{}", target)
        return self.page.goto(target, wait_until=wait_until)

    def screenshot(self, label: str = "screenshot", *, full_page: bool = True) -> Path:
        return capture_screenshot(self.page, label, full_page=full_page)
