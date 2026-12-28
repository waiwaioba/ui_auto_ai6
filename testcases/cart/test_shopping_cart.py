from __future__ import annotations

import json
import re

import allure
import pytest

from common.assertions import assert_count, assert_text, assert_url, assert_visible
from common.paths import TESTDATA_DIR
from pages.cart_page import CartPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

_CART = json.loads(
    (TESTDATA_DIR / "cart" / "cart001.json").read_text(encoding="utf-8")
)["cart001"]


@pytest.mark.cart
@allure.feature("购物车")
@allure.story("购物车商品信息校验")
@allure.title("Cart001 购物车测试")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("Cart001")
def test_cart001_shopping_cart(
    login_page: LoginPage,
    inventory_page: InventoryPage,
    cart_page: CartPage,
) -> None:
    account = _CART["account"]
    product = _CART["product"]

    with allure.step("1. 打开商城网站"):
        login_page.open()

    with allure.step("2. 登录"):
        assert_visible(login_page.login_form, description="登录表单")
        login_page.fill_credentials(account["username"], account["password"])
        login_page.submit()
        assert_url(
            inventory_page.page,
            re.compile(r"/inventory\.html$"),
            description="登录后的页面地址",
        )
        assert_text(inventory_page.products_title, "Products", description="商品页标题")

    with allure.step("3. 选择商品添加到购物车"):
        inventory_page.add_product_to_cart(product["name"])
        assert_text(
            inventory_page.cart_badge,
            product["quantity"],
            description="购物车角标数量",
        )

    with allure.step("4. 进入到购物车查看商品"):
        inventory_page.open_cart()
        assert_url(cart_page.page, re.compile(r"/cart\.html$"), description="购物车页面地址")
        assert_visible(cart_page.page_title, description="购物车页面标题")

        cart_item = cart_page.item(product["name"])
        assert_count(cart_page.product_names, 1, description="购物车商品条目数")
        assert_visible(cart_item.root, description="购物车中的对应商品")
        assert_text(cart_item.name, product["name"], description="购物车商品名称")
        assert_text(
            cart_item.description,
            product["description"],
            description="购物车商品描述",
        )
        assert_text(cart_item.price, product["price"], description="购物车商品价格")
        assert_text(
            cart_item.quantity,
            product["quantity"],
            description="购物车商品数量",
        )
