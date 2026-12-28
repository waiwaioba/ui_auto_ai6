from __future__ import annotations

from playwright.sync_api import Locator

from pages.base_page import BasePage


class CheckoutOverviewPage(BasePage):
    """SauceDemo checkout step two: order overview and submission."""

    def __init__(self, page, *, base_url: str | None = None) -> None:
        super().__init__(page, base_url=base_url)
        self._page_title = page.get_by_text("Checkout: Overview", exact=True)
        self._product_names = page.locator('[data-test="inventory-item-name"]')
        self._finish_button = page.get_by_role("button", name="Finish", exact=True)
        self._cancel_button = page.get_by_role("button", name="Cancel", exact=True)

    def submit_order(self) -> None:
        self.actions.click(self._finish_button, description="提交订单按钮")

    def cancel_order(self) -> None:
        self.actions.click(self._cancel_button, description="取消订单按钮")

    @property
    def product_names(self) -> Locator:
        return self._product_names

    @property
    def cancel_button(self) -> Locator:
        return self._cancel_button

    @property
    def page_title(self) -> Locator:
        return self._page_title
