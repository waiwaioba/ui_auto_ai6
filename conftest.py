from __future__ import annotations

import platform
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import pytest

from common.logger import configure_logging, logger
from common.paths import ROOT_DIR
from common.settings import ConfigurationError, Settings

pytest_plugins = [
    "fixtures.browser",
    "fixtures.auth",
    "fixtures.pages",
    "fixtures.artifacts",
]


def _package_version(name: str) -> str:
    try:
        return version(name)
    except PackageNotFoundError:
        return "unknown"


def pytest_configure(config: pytest.Config) -> None:
    try:
        settings = Settings.from_env()
        configure_logging(settings.log_level)
    except ConfigurationError as exc:
        raise pytest.UsageError(f"配置错误：{exc}") from exc
    logger.info(
        "开始测试会话 | browser={} | headed={} | timeout_ms={} | slow_mo_ms={}",
        settings.browser_name,
        not settings.headless,
        settings.timeout_ms,
        settings.slow_mo_ms,
    )


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    if int(exitstatus) == int(pytest.ExitCode.NO_TESTS_COLLECTED):
        return
    raw_results = getattr(session.config.option, "allure_report_dir", None)
    if not raw_results:
        return
    results_dir = Path(raw_results)
    if not results_dir.is_absolute():
        results_dir = ROOT_DIR / results_dir
    if not results_dir.is_dir():
        return

    properties = {
        "Browser": "Chromium",
        "Headless": str(Settings.from_env().headless).lower(),
        "Python": platform.python_version(),
        "Operating.System": platform.platform(),
        "Playwright.Version": _package_version("playwright"),
        "Pytest.Version": _package_version("pytest"),
    }
    try:
        content = "\n".join(f"{key}={value}" for key, value in properties.items()) + "\n"
        (results_dir / "environment.properties").write_text(content, encoding="utf-8")
    except OSError:
        logger.exception("写入 Allure 环境信息失败")
