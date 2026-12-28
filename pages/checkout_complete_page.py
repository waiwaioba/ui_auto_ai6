from __future__ import annotations

from playwright.sync_api import Locator

from pages.base_page import BasePage


class CheckoutCompletePage(BasePage):
    """SauceDemo order confirmation page."""

    def __init__(self, page, *, base_url: str | None = None) -> None:
        super().__init__(page, base_url=base_url)
        self._confirmation_heading = page.get_by_role(
            "heading", name="Thank you for your order!", exact=True
        )

    @property
    def confirmation_heading(self) -> Locator:
        return self._confirmation_heading
