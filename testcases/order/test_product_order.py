from __future__ import annotations

import json
import re

import allure
import pytest

from common.assertions import assert_hidden, assert_text, assert_url, assert_visible
from common.paths import TESTDATA_DIR
from pages.cart_page import CartPage
from pages.checkout_complete_page import CheckoutCompletePage
from pages.checkout_information_page import CheckoutInformationPage
from pages.checkout_overview_page import CheckoutOverviewPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

_ORDER = json.loads(
    (TESTDATA_DIR / "order" / "order001.json").read_text(encoding="utf-8")
)["order001"]
_ORDER002 = json.loads(
    (TESTDATA_DIR / "order" / "order002.json").read_text(encoding="utf-8")
)["order002"]


@pytest.mark.order
@allure.feature("商品下单")
@allure.story("商品下单")
@allure.title("Order001 商品下单")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("Order001")
def test_order001_product_order(
    login_page: LoginPage,
    inventory_page: InventoryPage,
    cart_page: CartPage,
    checkout_information_page: CheckoutInformationPage,
    checkout_overview_page: CheckoutOverviewPage,
    checkout_complete_page: CheckoutCompletePage,
) -> None:
    account = _ORDER["account"]
    product_name = _ORDER["product_name"]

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
        inventory_page.add_product_to_cart(product_name)
        assert_text(inventory_page.cart_badge, "1", description="购物车商品数量")

    with allure.step("4. 进入到购物车查看商品"):
        inventory_page.open_cart()
        assert_url(cart_page.page, re.compile(r"/cart\.html$"), description="购物车页面地址")
        assert_visible(cart_page.page_title, description="购物车页面标题")
        assert_text(cart_page.product_names, product_name, description="购物车中的商品名称")

    with allure.step("5. 选择商品结算"):
        cart_page.checkout()
        assert_url(
            checkout_information_page.page,
            re.compile(r"/checkout-step-one\.html$"),
            description="结算信息页面地址",
        )
        assert_visible(checkout_information_page.information_form, description="结算信息表单")

    with allure.step("6. 填写结算信息"):
        checkout_information_page.fill_information(**_ORDER["customer"])
        checkout_information_page.continue_to_overview()
        assert_url(
            checkout_overview_page.page,
            re.compile(r"/checkout-step-two\.html$"),
            description="订单确认页面地址",
        )
        assert_visible(checkout_overview_page.page_title, description="订单确认页面标题")
        assert_text(
            checkout_overview_page.product_names,
            product_name,
            description="订单中的商品名称",
        )

    with allure.step("7. 提交订单"):
        checkout_overview_page.submit_order()
        assert_url(
            checkout_complete_page.page,
            re.compile(r"/checkout-complete\.html$"),
            description="订单完成页面地址",
        )
        assert_visible(
            checkout_complete_page.confirmation_heading,
            description="订单提交成功提示",
        )


@pytest.mark.order
@allure.feature("商品下单")
@allure.story("商品下单异常")
@allure.title("Order002 商品下单异常")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("Order002")
def test_order002_cancel_order(
    login_page: LoginPage,
    inventory_page: InventoryPage,
    cart_page: CartPage,
    checkout_information_page: CheckoutInformationPage,
    checkout_overview_page: CheckoutOverviewPage,
    checkout_complete_page: CheckoutCompletePage,
) -> None:
    account = _ORDER002["account"]
    product_name = _ORDER002["product_name"]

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
        inventory_page.add_product_to_cart(product_name)
        assert_text(inventory_page.cart_badge, "1", description="购物车商品数量")

    with allure.step("4. 进入到购物车查看商品"):
        inventory_page.open_cart()
        assert_url(cart_page.page, re.compile(r"/cart\.html$"), description="购物车页面地址")
        assert_visible(cart_page.page_title, description="购物车页面标题")
        assert_text(cart_page.product_names, product_name, description="购物车中的商品名称")

    with allure.step("5. 选择商品结算"):
        cart_page.checkout()
        assert_url(
            checkout_information_page.page,
            re.compile(r"/checkout-step-one\.html$"),
            description="结算信息页面地址",
        )
        assert_visible(checkout_information_page.information_form, description="结算信息表单")

    with allure.step("6. 填写结算信息"):
        checkout_information_page.fill_information(**_ORDER002["customer"])
        checkout_information_page.continue_to_overview()
        assert_url(
            checkout_overview_page.page,
            re.compile(r"/checkout-step-two\.html$"),
            description="订单确认页面地址",
        )
        assert_visible(checkout_overview_page.page_title, description="订单确认页面标题")
        assert_text(
            checkout_overview_page.product_names,
            product_name,
            description="订单中的商品名称",
        )

    with allure.step("7. 提交订单选择取消"):
        assert_visible(checkout_overview_page.cancel_button, description="取消订单按钮")
        checkout_overview_page.cancel_order()
        assert_url(
            inventory_page.page,
            re.compile(r"/inventory\.html$"),
            description="取消订单后的页面地址",
        )
        assert_visible(inventory_page.products_title, description="取消订单后返回的商品页标题")
        assert_hidden(
            checkout_complete_page.confirmation_heading,
            description="订单提交成功提示",
        )
        assert_text(
            inventory_page.cart_badge,
            "1",
            description="取消订单后的购物车商品数量",
        )
