from __future__ import annotations

from re import Pattern

from playwright.sync_api import Locator, Page, expect

from common.logger import logger


def _label(description: str | None) -> str:
    return description or "页面元素"


def _timeout(timeout: float | None) -> dict[str, float]:
    return {} if timeout is None else {"timeout": timeout}


def assert_visible(
    locator: Locator,
    *,
    description: str | None = None,
    timeout: float | None = None,
) -> None:
    label = _label(description)
    expect(locator, message=f"{label} 应可见").to_be_visible(**_timeout(timeout))
    logger.success("断言通过：{} 可见", label)


def assert_hidden(
    locator: Locator,
    *,
    description: str | None = None,
    timeout: float | None = None,
) -> None:
    label = _label(description)
    expect(locator, message=f"{label} 应隐藏").to_be_hidden(**_timeout(timeout))
    logger.success("断言通过：{} 隐藏", label)


def assert_text(
    locator: Locator,
    expected: str | Pattern[str],
    *,
    description: str | None = None,
    timeout: float | None = None,
) -> None:
    label = _label(description)
    expect(locator, message=f"{label} 文本应匹配").to_have_text(
        expected, **_timeout(timeout)
    )
    logger.success("断言通过：{} 文本匹配", label)


def assert_contains_text(
    locator: Locator,
    expected: str | Pattern[str],
    *,
    description: str | None = None,
    timeout: float | None = None,
) -> None:
    label = _label(description)
    expect(locator, message=f"{label} 应包含指定文本").to_contain_text(
        expected, **_timeout(timeout)
    )
    logger.success("断言通过：{} 包含指定文本", label)


def assert_count(
    locator: Locator,
    expected: int,
    *,
    description: str | None = None,
    timeout: float | None = None,
) -> None:
    label = _label(description)
    expect(locator, message=f"{label} 数量应为 {expected}").to_have_count(
        expected, **_timeout(timeout)
    )
    logger.success("断言通过：{} 数量正确", label)


def assert_enabled(
    locator: Locator,
    *,
    description: str | None = None,
    timeout: float | None = None,
) -> None:
    label = _label(description)
    expect(locator, message=f"{label} 应可用").to_be_enabled(**_timeout(timeout))
    logger.success("断言通过：{} 可用", label)


def assert_checked(
    locator: Locator,
    *,
    description: str | None = None,
    timeout: float | None = None,
) -> None:
    label = _label(description)
    expect(locator, message=f"{label} 应已勾选").to_be_checked(**_timeout(timeout))
    logger.success("断言通过：{} 已勾选", label)


def assert_value(
    locator: Locator,
    expected: str | Pattern[str],
    *,
    description: str | None = None,
    timeout: float | None = None,
) -> None:
    label = _label(description)
    expect(locator, message=f"{label} 的值应匹配").to_have_value(
        expected, **_timeout(timeout)
    )
    logger.success("断言通过：{} 的值匹配", label)


def assert_url(
    page: Page,
    expected: str | Pattern[str],
    *,
    description: str | None = None,
    timeout: float | None = None,
) -> None:
    label = _label(description or "页面 URL")
    expect(page, message=f"{label} 应匹配").to_have_url(expected, **_timeout(timeout))
    logger.success("断言通过：{} 匹配", label)
