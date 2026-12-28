from __future__ import annotations

import json
import re

import allure
import pytest

from common.assertions import assert_text, assert_url, assert_visible
from common.paths import TESTDATA_DIR
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

_ACCOUNT = json.loads(
    (TESTDATA_DIR / "login" / "tc001_account.json").read_text(encoding="utf-8")
)["tc001"]


@pytest.mark.login
@allure.feature("用户登录")
@allure.story("用户登录")
@allure.title("TC001 用户登录")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("TC001")
def test_tc001_user_login(login_page: LoginPage, inventory_page: InventoryPage) -> None:
    with allure.step("1. 打开商城网站"):
        login_page.open()

    with allure.step("2. 进入登录页面"):
        assert_visible(login_page.login_form, description="登录表单")

    with allure.step("3. 输入用户名和密码"):
        login_page.fill_credentials(_ACCOUNT["username"], _ACCOUNT["password"])

    with allure.step("4. 点击登录按钮"):
        login_page.submit()

    with allure.step("5. 检查登录成功状态"):
        assert_url(
            inventory_page.page,
            re.compile(r"/inventory\.html$"),
            description="登录后的页面地址",
        )
        assert_text(inventory_page.products_title, "Products", description="商品页标题")
        inventory_page.open_menu()
        assert_visible(inventory_page.logout_button, description="退出登录按钮")
