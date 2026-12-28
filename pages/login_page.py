from __future__ import annotations

from playwright.sync_api import Locator

from pages.base_page import BasePage


class LoginPage(BasePage):
    """SauceDemo login page."""

    def __init__(self, page, *, base_url: str | None = None) -> None:
        super().__init__(page, base_url=base_url)
        self._login_form = page.get_by_role("form", name="Login", exact=True)
        self._username_input = page.get_by_role("textbox", name="Username", exact=True)
        self._password_input = page.get_by_role("textbox", name="Password", exact=True)
        self._login_button = page.get_by_role("button", name="Login", exact=True)

    def open(self) -> None:
        self.goto("/")

    def fill_credentials(self, username: str, password: str) -> None:
        self.actions.fill(self._username_input, username, description="用户名输入框")
        self.actions.fill(self._password_input, password, description="密码输入框")

    def submit(self) -> None:
        self.actions.click(self._login_button, description="登录按钮")

    @property
    def login_form(self) -> Locator:
        return self._login_form
