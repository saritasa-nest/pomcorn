from collections.abc import Callable
from typing import Any
from unittest.mock import MagicMock

import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from pomcorn import Page


class AppPage(Page):
    """Test page with specified application root."""

    APP_ROOT = "https://example.com/"


class PageWithArgs(AppPage):
    """Test page that requires additional init arguments."""

    def __init__(
        self,
        webdriver: WebDriver,
        name: str,
        *,
        flag: bool = False,
        **kwargs,
    ):
        self.name = name
        self.flag = flag
        super().__init__(webdriver, **kwargs)


class PageWithoutAppRoot(Page):
    """Test page without specified application root."""


def test_open() -> None:
    """Check that `open` navigates to application root."""
    webdriver = MagicMock()
    page = AppPage.open(webdriver)
    webdriver.get.assert_called_once_with(url="https://example.com/")
    assert page.app_root == "https://example.com/"


def test_open_with_custom_app_root() -> None:
    """Check that `open` uses and stores passed `app_root`."""
    webdriver = MagicMock()
    page = AppPage.open(webdriver, app_root="https://custom.com")
    webdriver.get.assert_called_once_with(url="https://custom.com/")
    assert page.app_root == "https://custom.com"


def test_open_passes_args_to_init() -> None:
    """Check that `open` passes additional arguments to page init."""
    webdriver = MagicMock()
    page = PageWithArgs.open(webdriver, "test", flag=True)
    assert page.name == "test"
    assert page.flag


def test_open_from_url() -> None:
    """Check that `open_from_url` navigates to relative URL."""
    webdriver = MagicMock()
    page = PageWithArgs.open_from_url(webdriver, "test", path="/some/path")
    webdriver.get.assert_called_once_with(
        url="https://example.com/some/path",
    )
    assert page.name == "test"


def test_page_without_app_root_init() -> None:
    """Check that page without application root can be initialized."""
    page = PageWithoutAppRoot(MagicMock())
    assert page.app_root is None


@pytest.mark.parametrize(
    "open_page",
    [
        lambda webdriver: PageWithoutAppRoot.open(webdriver),
        lambda webdriver: PageWithoutAppRoot.open_from_url(
            webdriver,
            path="/path",
        ),
        lambda webdriver: PageWithoutAppRoot(webdriver).navigate_relative(),
    ],
)
def test_page_without_app_root_navigation(
    open_page: Callable[[MagicMock], Any],
) -> None:
    """Check that navigation without application root raises clear error."""
    webdriver = MagicMock()
    with pytest.raises(ValueError, match="application root is not specified"):
        open_page(webdriver)
    webdriver.get.assert_not_called()
