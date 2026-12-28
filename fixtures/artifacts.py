from __future__ import annotations

from collections.abc import Iterator

import allure
import pytest
from playwright.sync_api import Page

from common.logger import logger
from common.screenshots import capture_screenshot
from fixtures.browser import PAGES_KEY


@pytest.fixture(autouse=True)
def _test_log_context(request: pytest.FixtureRequest) -> Iterator[None]:
    with logger.contextualize(test_id=request.node.nodeid):
        logger.info("用例开始")
        yield
        logger.info("用例结束")


def _failure_summary(report: pytest.TestReport) -> str:
    crash = getattr(report.longrepr, "reprcrash", None)
    summary = getattr(crash, "message", None) or str(report.longrepr)
    return " ".join(str(summary).split())[:500]


def _attach_failure_screenshots(item: pytest.Function, report: pytest.TestReport) -> None:
    pages: list[Page] = item.stash.get(PAGES_KEY, [])
    for index, page in enumerate(pages, start=1):
        if page.is_closed():
            continue
        try:
            path = capture_screenshot(
                page,
                f"{item.nodeid}_failure_{index}",
                full_page=True,
            )
            allure.attach.file(
                str(path),
                name=f"失败截图 {index}",
                attachment_type=allure.attachment_type.PNG,
            )
        except Exception:
            # A screenshot failure must never hide the original test failure.
            logger.exception("失败截图或 Allure 附件写入失败：{}", item.nodeid)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo) -> Iterator[None]:
    outcome = yield
    report: pytest.TestReport = outcome.get_result()

    if report.when in {"setup", "call"} and report.failed and isinstance(item, pytest.Function):
        _attach_failure_screenshots(item, report)

    with logger.contextualize(test_id=item.nodeid):
        if report.when == "setup":
            if report.failed:
                logger.error("前置失败：{}", _failure_summary(report))
            elif report.skipped:
                logger.warning("用例跳过：{}", _failure_summary(report))
        elif report.when == "call":
            if report.passed:
                logger.success("用例通过")
            elif report.failed:
                logger.error("用例失败：{}", _failure_summary(report))
            elif report.skipped:
                logger.warning("用例跳过：{}", _failure_summary(report))
        elif report.when == "teardown" and report.failed:
            logger.error("清理失败：{}", _failure_summary(report))
