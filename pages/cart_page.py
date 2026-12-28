from __future__ import annotations

import re
from dataclasses import dataclass

from playwright.sync_api import Locator

from pages.base_page import BasePage


@dataclass(frozen=True, slots=True)
class CartItemLocators:
    """Locators for one product row in the shopping cart."""

    root: Locator
    name: Locator
    description: Locator
    price: Locator
    quantity: Locator


class CartPage(BasePage):
    """SauceDemo shopping cart page."""

    def __init__(self, page, *, base_url: str | None = None) -> None:
        super().__init__(page, base_url=base_url)
        self._page_title = page.get_by_text("Your Cart", exact=True)
        self._cart_items = page.locator(
            '[data-test="cart-list"] [data-test="inventory-item"]'
        )
        self._product_names = self._cart_items.locator(
            '[data-test="inventory-item-name"]'
        )
        self._checkout_button = page.get_by_role("button", name="Checkout", exact=True)

    def checkout(self) -> None:
        self.actions.click(self._checkout_button, description="结算按钮")

    def item(self, product_name: str) -> CartItemLocators:
        """Return the cart row matching a product name exactly."""
        matching_name = (
            self.page.locator('[data-test="inventory-item-name"]')
            .filter(has_text=re.compile(rf"^{re.escape(product_name)}$"))
        )
        root = self._cart_items.filter(has=matching_name)
        return CartItemLocators(
            root=root,
            name=root.locator('[data-test="inventory-item-name"]'),
            description=root.locator('[data-test="inventory-item-desc"]'),
            price=root.locator('[data-test="inventory-item-price"]'),
            quantity=root.locator('[data-test="item-quantity"]'),
        )

    @property
    def product_names(self) -> Locator:
        return self._product_names

    @property
    def page_title(self) -> Locator:
        return self._page_title
