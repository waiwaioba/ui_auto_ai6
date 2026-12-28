from __future__ import annotations

from collections.abc import Callable
from typing import Any, TypeVar

import pytest
from playwright.sync_api import Page

from common.settings import Settings
from pages.base_page import BasePage
from pages.cart_page import CartPage
from pages.checkout_complete_page import CheckoutCompletePage
from pages.checkout_information_page import CheckoutInformationPage
from pages.checkout_overview_page import CheckoutOverviewPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

PageT = TypeVar("PageT", bound=BasePage)


@pytest.fixture
def page_factory(page: Page, settings: Settings) -> Callable[..., BasePage]:
    """Create a page object from the current Page.

    After adding a concrete page class, add a page-specific fixture here that
    depends on page (or authenticated_page) and Settings. Tests then request
    that fixture instead of constructing page objects themselves.
    """

    def create(page_class: type[PageT], **kwargs: Any) -> PageT:
        kwargs.setdefault("base_url", settings.base_url)
        return page_class(page, **kwargs)

    return create


@pytest.fixture
def login_page(page_factory) -> LoginPage:
    return page_factory(LoginPage)


@pytest.fixture
def inventory_page(page_factory) -> InventoryPage:
    return page_factory(InventoryPage)


@pytest.fixture
def cart_page(page_factory) -> CartPage:
    return page_factory(CartPage)


@pytest.fixture
def checkout_information_page(page_factory) -> CheckoutInformationPage:
    return page_factory(CheckoutInformationPage)


@pytest.fixture
def checkout_overview_page(page_factory) -> CheckoutOverviewPage:
    return page_factory(CheckoutOverviewPage)


@pytest.fixture
def checkout_complete_page(page_factory) -> CheckoutCompletePage:
    return page_factory(CheckoutCompletePage)
