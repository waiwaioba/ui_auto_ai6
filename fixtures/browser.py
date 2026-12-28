from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from playwright.sync_api import (
    Browser,
    BrowserContext,
    Page,
    Playwright,
    sync_playwright,
)

from common.browser import (
    close_page,
    create_browser_context,
    create_page,
    launch_browser,
)
from common.logger import logger
from common.settings import Settings

ContextFactory = Callable[..., BrowserContext]
PAGES_KEY: pytest.StashKey[list[Page]] = pytest.StashKey()


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings.from_env()


@pytest.fixture(scope="session")
def playwright_instance() -> Iterator[Playwright]:
    with sync_playwright() as playwright:
        yield playwright


@pytest.fixture(scope="session")
def browser(
    playwright_instance: Playwright,
    settings: Settings,
) -> Iterator[Browser]:
    browser_instance = launch_browser(playwright_instance, settings)
    try:
        yield browser_instance
    finally:
        try:
            browser_instance.close()
            logger.info("浏览器已关闭")
        except Exception:
            logger.exception("关闭浏览器失败")


@pytest.fixture
def context_factory(
    browser: Browser,
    settings: Settings,
) -> Iterator[ContextFactory]:
    """Create one isolated context per call and close all of them on teardown."""
    contexts: list[BrowserContext] = []

    def create(*, storage_state: Path | None = None) -> BrowserContext:
        context = create_browser_context(browser, settings, storage_state=storage_state)
        contexts.append(context)
        return context

    try:
        yield create
    finally:
        for context in reversed(contexts):
            try:
                context.close()
            except Exception:
                logger.exception("关闭浏览器上下文失败")


@pytest.fixture
def context(context_factory: ContextFactory) -> BrowserContext:
    return context_factory()


@pytest.fixture(autouse=True)
def _page_registry(request: pytest.FixtureRequest) -> Iterator[list[Page]]:
    """Keep test pages discoverable by the failure-screenshot hook."""
    registry: list[Page] = []
    request.node.stash[PAGES_KEY] = registry
    yield registry


@pytest.fixture
def page(
    context: BrowserContext,
    _page_registry: list[Page],
) -> Iterator[Page]:
    page_instance = create_page(context)
    _page_registry.append(page_instance)
    try:
        yield page_instance
    finally:
        close_page(page_instance)
