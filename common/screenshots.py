from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from playwright.sync_api import Page

from common.logger import logger
from common.paths import SCREENSHOTS_DIR


def _safe_label(label: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", label).strip("._-")
    return cleaned[:80] or "screenshot"


def capture_screenshot(
    page: Page,
    label: str = "screenshot",
    *,
    full_page: bool = True,
    directory: Path = SCREENSHOTS_DIR,
) -> Path:
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    path = directory / f"{timestamp}_{_safe_label(label)}.png"
    page.screenshot(path=str(path), full_page=full_page)
    logger.info("截图已保存：{}", path)
    return path
