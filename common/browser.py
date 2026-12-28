from __future__ import annotations

from pathlib import Path
from typing import Any

from playwright.sync_api import Browser, BrowserContext, Page, Playwright

from common.logger import logger
from common.paths import DEFAULT_AUTH_STATE, ROOT_DIR
from common.settings import Settings


def launch_browser(playwright: Playwright, settings: Settings) -> Browser:
    browser_type = getattr(playwright, settings.browser_name)
    browser = browser_type.launch(
        headless=settings.headless,
        slow_mo=settings.slow_mo_ms,
    )
    logger.info(
        "浏览器已启动 | browser={} | headed={} | slow_mo_ms={}",
        settings.browser_name,
        not settings.headless,
        settings.slow_mo_ms,
    )
    return browser


def create_browser_context(
    browser: Browser,
    settings: Settings,
    *,
    storage_state: Path | None = None,
) -> BrowserContext:
    options: dict[str, Any] = {
        "viewport": {"width": 1440, "height": 900},
    }
    if settings.base_url:
        options["base_url"] = settings.base_url
    if storage_state is not None:
        options["storage_state"] = str(storage_state)

    context = browser.new_context(**options)
    context.set_default_timeout(settings.timeout_ms)
    context.set_default_navigation_timeout(settings.navigation_timeout_ms)
    return context


def create_page(context: BrowserContext) -> Page:
    page = context.new_page()
    logger.debug("已创建新的浏览器页面")
    return page


def close_page(page: Page) -> None:
    if page.is_closed():
        return
    try:
        page.close()
    except Exception:
        # Teardown must not replace the original test failure.
        logger.exception("关闭页面失败")


def save_storage_state(page: Page, destination: Path = DEFAULT_AUTH_STATE) -> Path:
    """Persist the current context's cookies/local storage without logging it."""
    destination = Path(destination).expanduser()
    if not destination.is_absolute():
        destination = ROOT_DIR / destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    page.context.storage_state(path=str(destination))
    logger.info("登录状态已保存：{}", destination)
    return destination
