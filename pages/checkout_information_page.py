from __future__ import annotations

from playwright.sync_api import Locator

from pages.base_page import BasePage


class CheckoutInformationPage(BasePage):
    """SauceDemo checkout step one: customer information."""

    def __init__(self, page, *, base_url: str | None = None) -> None:
        super().__init__(page, base_url=base_url)
        self._information_form = page.get_by_role(
            "form", name="Checkout information", exact=True
        )
        self._first_name_input = page.get_by_role("textbox", name="First Name", exact=True)
        self._last_name_input = page.get_by_role("textbox", name="Last Name", exact=True)
        self._postal_code_input = page.get_by_role(
            "textbox", name="Zip/Postal Code", exact=True
        )
        self._continue_button = page.get_by_role("button", name="Continue", exact=True)

    def fill_information(self, first_name: str, last_name: str, postal_code: str) -> None:
        self.actions.fill(
            self._first_name_input, first_name, description="名输入框"
        )
        self.actions.fill(self._last_name_input, last_name, description="姓输入框")
        self.actions.fill(
            self._postal_code_input, postal_code, description="邮政编码输入框"
        )

    def continue_to_overview(self) -> None:
        self.actions.click(self._continue_button, description="继续结算按钮")

    @property
    def information_form(self) -> Locator:
        return self._information_form
