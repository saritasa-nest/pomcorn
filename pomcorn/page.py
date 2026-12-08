from typing import Self

from selenium.webdriver.remote.webdriver import WebDriver

from .web_view import WebView


class Page(WebView):
    """The class for representing a web page.

    It contains the element and components of the page and utils methods for
    page manipulation.

    """

    # The base URL of the application. Can be left as `None` for pages that
    # don't have a known base URL (e.g. third-party auth pages that the app
    # redirects to). Such pages can't be opened via `open`/`open_from_url` or
    # navigated with `navigate_relative`, but can be initialized directly
    # after redirection.
    APP_ROOT: str | None = None

    def __init__(
        self,
        webdriver: WebDriver,
        *,
        app_root: str | None = None,
        wait_timeout: float = 5.0,
        poll_frequency: float = 0.01,
    ):
        """Initialize page.

        Call `wait_until_loaded` method after initialization.

        Args:
            webdriver: Instance of a class for managing the browser.
            app_root: The URL of base page, by default the value of `APP_ROOT`
                attribute is used.
            wait_timeout: Number of seconds before timing out.
            poll_frequency: Time between checks of `wait` condition, lower
                interval - faster checks. This allows to improve overall tests
                speed.

        """
        self.app_root = app_root or self.APP_ROOT
        super().__init__(
            webdriver,
            wait_timeout=wait_timeout,
            poll_frequency=poll_frequency,
        )
        self.wait_until_loaded()

    def check_page_is_loaded(self) -> bool:
        """Return result of check that the page is loaded.

        Some pages can be slow to load and cause problems checking for unloaded
        items. To be sure the page is loaded, this property should return the
        result of checking for the slowest parts of the page.

        """
        return True

    @classmethod
    def open(cls, *args, **kwargs) -> Self:
        """Open page and initialize page object.

        Navigate to application root (`app_root` argument or `APP_ROOT`
        attribute) and initialize page object.

        Args:
            *args: Positional arguments passed to `open_from_url`.
            **kwargs: Keyword arguments passed to `open_from_url`.

        """
        return cls.open_from_url(*args, path="/", **kwargs)

    @classmethod
    def open_from_url(
        cls,
        webdriver: WebDriver,
        *args,
        path: str,
        app_root: str | None = None,
        **kwargs,
    ) -> Self:
        """Open page from relative path and initialize page object.

        Add `path` to `app_root` in browser URL.

        Args:
            webdriver: Instance of a WebDriver class for managing the browser.
            *args: Additional positional arguments passed to the
                page object initialization.
            path: Relative URL.
            app_root: The URL of page, by default the value of `APP_ROOT`
                attribute is used.
            **kwargs: Additional keyword arguments passed to the
                page object initialization.

        """
        # Pass `app_root` to init only if it is specified to not require
        # each page `__init__` method to accept `app_root` argument
        if app_root:
            kwargs["app_root"] = app_root

        # We don't use `page.navigate_relative` here because we need to
        # navigate to relative url before page is initialized, since otherwise
        # `wait_until_loaded` method in page `__init__` method might fail.
        webdriver.get(
            url=cls._get_full_relative_url(app_root or cls.APP_ROOT, path),
        )
        return cls(webdriver, *args, **kwargs)

    def refresh(self) -> None:
        """Refresh web page and wait until it is loaded."""
        self.webdriver.refresh()
        self.wait_until_loaded()

    def wait_until_loaded(self, timeout: float | None = None) -> None:
        """Wait until page is loaded."""
        wait = self.get_wait(timeout)
        wait.until(
            method=lambda _: self.check_page_is_loaded(),
            message=(
                f"Page `{self.__class__}` didn't loaded in "
                f"{wait._timeout} seconds! Didn't wait for `True` from "
                "`check_page_is_loaded` method."
            ),
        )

    def navigate(self, url: str) -> None:
        """Navigate absolute URL.

        Replace the browser URL with the entered one.

        """
        self.webdriver.get(url)

    def navigate_relative(self, relative_url: str = "/") -> None:
        """Navigate to URL relative to application root.

        Args:
            relative_url (str): Relative URL

        """
        self.webdriver.get(
            self._get_full_relative_url(self.app_root, relative_url),
        )

    def click_on_page(self) -> None:
        """Click on (1, 1) coordinates of page (left upper corner).

        Allows you to move focus away from an element, for example, if it
        is currently unavailable for interaction.

        """
        from selenium.webdriver.common.actions.action_builder import (
            ActionBuilder,
        )

        action = ActionBuilder(self.webdriver)
        action.pointer_action.move_to_location(1, 1).click()
        action.perform()

    @classmethod
    def _get_full_relative_url(
        cls,
        app_root: str | None,
        relative_url: str,
    ) -> str:
        """Add relative URL to application root URL.

        Args:
            app_root: The URL of page, by default the value of `APP_ROOT`
                attribute is used.
            relative_url (str): Relative URL

        Raises:
            ValueError: If `app_root` is not specified.

        """
        if not app_root:
            raise ValueError(
                f"Can't build URL for `{cls.__name__}`: application root is "
                "not specified. Set `APP_ROOT` attribute of the page or pass "
                "`app_root` argument.",
            )
        # https://www.youtube.com/ -> https://www.youtube.com
        app_root = app_root.removesuffix("/")
        # /watch_list -> watch_list
        relative_url = relative_url.removeprefix("/")

        return f"{app_root}/{relative_url}"
