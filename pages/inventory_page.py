from __future__ import annotations

import re

from playwright.sync_api import Locator

from pages.base_page import BasePage


class InventoryPage(BasePage):
    """SauceDemo product inventory page shown after a successful login."""

    def __init__(self, page, *, base_url: str | None = None) -> None:
        super().__init__(page, base_url=base_url)
        self._products_title = page.get_by_text("Products", exact=True)
        self._menu_button = page.get_by_role("button", name="Open Menu", exact=True)
        self._logout_button = page.get_by_role("button", name="Logout", exact=True)
        self._cart_link = page.locator('[data-test="shopping-cart-link"]')
        self._cart_badge = page.locator('[data-test="shopping-cart-badge"]')

    def open_menu(self) -> None:
        self.actions.click(self._menu_button, description="打开主菜单")

    def add_product_to_cart(self, product_name: str) -> None:
        product = self.page.locator('[data-test="inventory-item"]').filter(
            has=self.page.locator(
                '[data-test="inventory-item-name"]',
                has_text=re.compile(rf"^{re.escape(product_name)}$"),
            )
        )
        add_button = product.get_by_role("button", name="Add to cart", exact=True)
        self.actions.click(add_button, description=f"添加商品到购物车：{product_name}")

    def open_cart(self) -> None:
        self.actions.click(self._cart_link, description="购物车入口")

    @property
    def products_title(self) -> Locator:
        return self._products_title

    @property
    def logout_button(self) -> Locator:
        return self._logout_button

    @property
    def cart_badge(self) -> Locator:
        return self._cart_badge
