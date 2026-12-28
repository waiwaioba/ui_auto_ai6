from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
TESTDATA_DIR = ROOT_DIR / "testdata"
LOGS_DIR = ROOT_DIR / "logs"
LOG_FILE = LOGS_DIR / "ui-tests.log"
REPORTS_DIR = ROOT_DIR / "reports"
SCREENSHOTS_DIR = REPORTS_DIR / "screenshots"
ALLURE_RESULTS_DIR = REPORTS_DIR / "allure-results"
ALLURE_REPORT_DIR = REPORTS_DIR / "allure-report"
DEFAULT_AUTH_STATE = TESTDATA_DIR / "auth" / "storage_state.json"


def ensure_directory(path: Path) -> Path:
    """Create a runtime directory when it is needed and return it."""
    path.mkdir(parents=True, exist_ok=True)
    return path
