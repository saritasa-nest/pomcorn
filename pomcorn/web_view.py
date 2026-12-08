from contextlib import contextmanager

from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver import ActionChains
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait

from pomcorn.element import PomcornElement, XPathElement

from . import locators, waits_conditions
from .locators.base_locators import TInitLocator


class WebView:
    """Class for storing basic shortcuts for interacting with the browser."""

    # Default number of seconds to wait for the element to appear in
    # `wait_until_locator_invisible_with_delay` method. Can be overridden in
    # subclasses.
    appearance_timeout: float = 2.0

    # Exceptions ignored by `WebDriverWait` while polling wait conditions.
    # `StaleElementReferenceException` is ignored because an element may be
    # re-rendered during waiting (e.g. "flash" buttons that briefly change
    # their label to "Saving..."), so instead of failing, wait re-checks the
    # condition with a fresh element. Can be overridden in subclasses.
    wait_ignored_exceptions: tuple[type[Exception], ...] = (
        StaleElementReferenceException,
    )

    def __init__(
        self,
        webdriver: WebDriver,
        *,
        app_root: str,
        wait_timeout: float,
        poll_frequency: float = 0,
    ):
        """Initialize webview.

        Args:
            webdriver: Instance of a class for managing the browser.
            app_root: The URL of browser.
            wait_timeout: Number of seconds before timing out.
            poll_frequency: Time between checks of `wait` condition, lower
                interval - faster checks. This allows to improve overall tests
                speed.

        """
        self.webdriver = webdriver
        self.app_root = app_root
        self.wait_timeout = wait_timeout
        self.poll_frequency = poll_frequency
        self.wait = self.get_wait(self.wait_timeout)

    def init_element(
        self,
        locator: TInitLocator,
    ) -> PomcornElement[TInitLocator]:
        """Shortcut for initializing Element instances.

        Note: To be consistent with the method of the same name in
        ``Component``, try to use keyword when specifying the ``locator``
        argument whenever possible.

        Args:
            locator: Instance of a class to locate the element in the browser.

        """
        return PomcornElement(web_view=self, locator=locator)

    def init_elements(
        self,
        locator: locators.XPathLocator,
    ) -> list[XPathElement]:
        """Shortcut for initializing many Element instances via single locator.

        Note: Only supports Xpath locators.

        Note: To be consistent with the method of the same name in
        ``Component``, try to use keyword when specifying the ``locator``
        argument whenever possible.

        Args:
            locator: Instance of a class to locate the element in the browser.

        """
        assert isinstance(
            locator,
            locators.XPathLocator,
        ), "Only supports Xpath locators!"
        elements_count = len(self._get_elements(locator=locator))
        return [
            self.init_element(
                locator=locators.XPathLocator(
                    query=f"({locator.query})[{index + 1}]",
                ),
            )
            for index in range(elements_count)
        ]

    def iter_locators(
        self,
        locator: locators.XPathLocator,
        only_visible: bool = False,
    ) -> list[locators.XPathLocator]:
        """Get the list of the locators where each of them match an element.

        For example, there are multiple elements on the page that matches
        `XPathLocator("//a")`.

        This method return the set of locators like:
        * `XPathLocator("(//a)[1]")`
        * `XPathLocator("(//a)[2]")`

        Args:
            locator: Instance of a class to locate the element in the browser.
            only_visible: Flag for viewing visible elements. If this is `True`
                (default), then this method will only get visible elements,
                otherwise all the elements (including not visible) will be
                counted.

        """
        elements_count = len(
            self._get_elements(locator=locator, only_visible=only_visible),
        )
        # Need to wrap it into parentheses to iterate by index when locator
        # is complex: https://sqa.stackexchange.com/a/39465
        return [
            locators.XPathLocator(query=f"({locator.query})[{index}]")
            for index in range(1, elements_count + 1)
        ]

    def get_wait(
        self,
        timeout: float | None = None,
    ) -> WebDriverWait[WebDriver]:
        """Get `WebDriverWait` instance.

        If no arguments are provided, returns the default wait instance.

        Exceptions from `wait_ignored_exceptions` (by default
        `StaleElementReferenceException`) are ignored during waiting: if the
        element is re-rendered while waiting, the condition is checked again
        instead of propagating the exception to the caller.

        """
        if not timeout:
            return self.wait

        return WebDriverWait(
            driver=self.webdriver,
            timeout=timeout,
            poll_frequency=self.poll_frequency,
            ignored_exceptions=self.wait_ignored_exceptions,
        )

    @property
    def current_url(self) -> str:
        """Return the current webdriver URL."""
        return self.webdriver.current_url

    def _get_element(
        self,
        locator: locators.Locator,
        only_visible: bool = True,
    ) -> WebElement:
        """Get WebElement from page by using locator.

        Args:
            locator: Instance of a class to locate the element in the browser.
            only_visible: Flag for viewing visible elements. If this is `True`
                (default), then this method will only get visible elements,
                otherwise all the elements (including not visible) will be
                counted.

        """
        if only_visible:
            self.wait_until_locator_visible(locator=locator)
        return self.webdriver.find_element(*locator)

    def _get_elements(
        self,
        locator: locators.Locator,
        only_visible: bool = False,
    ) -> list[WebElement]:
        """Get WebElements from page by using locator.

        Args:
            locator: Instance of a class to locate the element in the browser.
            only_visible: Flag for viewing visible elements. If this is `True`,
                then this method will only get visible elements, otherwise
                all (default) the elements (including not visible) will be
                counted.

        """
        if only_visible:
            self.wait_until_locator_visible(locator=locator)
        return self.webdriver.find_elements(*locator)

    def wait_until_url_contains(
        self,
        url: str,
        timeout: float | None = None,
    ) -> None:
        """Wait until browser's url contains input url.

        By default, method waits for `self.wait_timeout` seconds.
        If you need to change timeout, you can specify it in `timeout`
        argument.

        Raises:
            TimeoutException: If after `self.wait._timeout` seconds the wait
                has not ended.

        """
        wait = self.get_wait(timeout)
        wait.until(
            method=expected_conditions.url_contains(url),
            message=(
                f"Url doesn't contain `{url}` in {wait._timeout} "
                f"seconds! The current URL is `{self.current_url}`."
            ),
        )

    def wait_until_url_not_contains(
        self,
        url: str,
        timeout: float | None = None,
    ) -> None:
        """Wait until browser's url doesn't not contains input url.

        By default, method waits for `self.wait_timeout` seconds.
        If you need to change timeout, you can specify it in `timeout`
        argument.

        Raises:
            TimeoutException: If after `self.wait._timeout` seconds the wait
                has not ended.

        """
        wait = self.get_wait(timeout)
        wait.until(
            method=waits_conditions.url_not_matches(url),
            message=(
                f"Url does contain `{url}` in {wait._timeout} seconds! "
                f"The current URL is `{self.current_url}`."
            ),
        )

    def wait_until_url_changes(
        self,
        url: str | None = None,
        timeout: float | None = None,
    ) -> None:
        """Wait until url changes.

        Args:
            url: Browser URL which should be changed. If the argument is not
                input, will be used `self.current_url`.
            timeout: Number of seconds to wait until timing out. By default,
                method waits for `self.wait_timeout` seconds.

        Raises:
            TimeoutException: If after `self.wait._timeout` seconds the wait
                has not ended.

        """
        url = url or self.current_url
        wait = self.get_wait(timeout)
        wait.until(
            method=expected_conditions.url_changes(url),
            message=(
                f"Url didn't changed from {url} in {wait._timeout} "
                f"seconds! The current URL is `{self.current_url}`."
            ),
        )

    def wait_until_locator_visible(
        self,
        locator: locators.Locator,
        timeout: float | None = None,
    ) -> None:
        """Wait until element matching locator becomes visible.

        Args:
            locator: Instance of a class to locate the element in the browser.
            timeout: Number of seconds to wait until timing out. By default,
                method waits for `self.wait_timeout` seconds.

        Raises:
            TimeoutException: If after `self.wait._timeout` seconds the wait
                has not ended.

        """
        wait = self.get_wait(timeout)
        wait.until(
            method=expected_conditions.visibility_of_element_located(
                locator=(locator.by, locator.query),
            ),
            message=f"Unable to locate {locator} in {wait._timeout} seconds!",
        )

    def wait_until_locator_invisible(
        self,
        locator: locators.Locator,
        timeout: float | None = None,
    ) -> None:
        """Wait until element matching locator becomes invisible.

        Args:
            locator: Instance of a class to locate the element in the browser.
            timeout: Number of seconds to wait until timing out. By default,
                method waits for `self.wait_timeout` seconds.

        Raises:
            TimeoutException: If after `self.wait._timeout` seconds the wait
                has not ended.

        """
        wait = self.get_wait(timeout)
        wait.until(
            method=expected_conditions.invisibility_of_element_located(
                locator=(locator.by, locator.query),
            ),
            message=(
                f"{locator} is still visible in {wait._timeout} seconds!"
            ),
        )

    def wait_until_locator_invisible_with_delay(
        self,
        locator: locators.Locator,
        appearance_timeout: float | None = None,
        timeout: float | None = None,
    ) -> None:
        """Wait until element appears and then becomes invisible.

        Useful for transient elements (loading spinners, progress bars, etc.)
        that may not appear immediately after the triggering action. In such
        cases a plain `wait_until_locator_invisible` succeeds immediately
        because the element is not displayed yet.

        The method waits for the element to become visible for
        `appearance_timeout` seconds. If it appears, waits until it becomes
        invisible. If it doesn't appear, execution continues without error.

        Args:
            locator: Instance of a class to locate the element in the browser.
            appearance_timeout: Number of seconds to wait for the element to
                appear. By default, `self.appearance_timeout` is used.
            timeout: Number of seconds to wait for the element to become
                invisible after it appeared. By default, method waits for
                `self.wait_timeout` seconds.

        Raises:
            TimeoutException: If the element appeared and after `timeout`
                seconds it is still visible.

        """
        try:
            self.wait_until_locator_visible(
                locator=locator,
                timeout=appearance_timeout or self.appearance_timeout,
            )
        except TimeoutException:
            # Element didn't appear, so there is nothing to wait for
            return
        self.wait_until_locator_invisible(locator=locator, timeout=timeout)

    def wait_until_clickable(
        self,
        locator: locators.Locator,
        timeout: float | None = None,
    ) -> None:
        """Wait until element matching locator becomes clickable.

        Args:
            locator: Instance of a class to locate the element in the browser.
            timeout: Number of seconds to wait until timing out. By default,
                method waits for `self.wait_timeout` seconds.

        Raises:
            TimeoutException: If after `self.wait._timeout` seconds the wait
                has not ended.

        """
        wait = self.get_wait(timeout)
        wait.until(
            method=expected_conditions.element_to_be_clickable(
                mark=(locator.by, locator.query),
            ),
            message=(
                f"{locator} isn't clickable after {wait._timeout} seconds!"
            ),
        )

    def wait_until_text_is_in_element(
        self,
        text: str,
        locator: locators.Locator,
        timeout: float | None = None,
    ) -> None:
        """Wait until text is present in the specified element by locator.

        Args:
            locator: Instance of a class to locate the element in the browser.
            text: Text that should be presented in element.
            timeout: Number of seconds to wait until timing out. By default,
                method waits for `self.wait_timeout` seconds.

        Raises:
            TimeoutException: If after `self.wait._timeout` seconds the wait
                has not ended.

        """
        wait = self.get_wait(timeout)
        wait.until(
            method=expected_conditions.text_to_be_present_in_element(
                locator=(locator.by, locator.query),
                text_=text,
            ),
            message=(
                f"{locator} doesn't have `{text}` after {wait._timeout} "
                "seconds!"
            ),
        )

    def wait_until_not_exists_in_dom(
        self,
        element: PomcornElement[locators.TLocator_co] | locators.TLocator_co,
        timeout: float | None = None,
    ):
        """Wait until element ceases to exist in DOM.

        Args:
            element: Instance of a class to locate the element in the browser
                or instance of element.
            timeout: Number of seconds to wait until timing out. By default,
                method waits for `self.wait_timeout` seconds.

        Raises:
            TimeoutException: If after `self.wait._timeout` seconds the wait
                has not ended.

        """
        wait = self.get_wait(timeout)
        wait.until(
            method=waits_conditions.element_not_exists_in_dom(element),
            message=(
                f"{element} is still exists in DOM after {wait._timeout} "
                "seconds!"
            ),
        )

    def drag_and_drop(self, source: WebElement, target: WebElement):
        """Perform drag and drop.

        Args:
            source: The web element instance to drag.
            target: The web element instance to drag into.

        """
        ActionChains(self.webdriver).drag_and_drop(source, target).perform()

    def scroll_to(self, target: WebElement):
        """Scroll page to target.

        Scroll to the center of target vertically and to the center of target
        horizontally.

        Args:
            target: The web element instance to scroll to.

        """
        # behavior="instant" - to scroll without animation
        # block="center" - vertical scrolling up to center
        # inline="center"- horizontal scrolling up to center
        script = (
            "arguments[0].scrollIntoView("
            "{behavior: 'instant', block: 'center', inline: 'center'}"
            ");"
        )
        self.webdriver.execute_script(script, target)

    def scroll_to_top(self):
        """Scroll browser to top."""
        self.webdriver.execute_script(
            script="window.scrollBy(0, -document.body.scrollHeight)",
        )

    def scroll_to_bottom(self):
        """Scroll browser to bottom."""
        self.webdriver.execute_script(
            script="window.scrollBy(0, document.body.scrollHeight)",
        )

    def get_input_value(self, label: str) -> str:
        """Find input element by label and get it's value."""
        return self.init_element(
            locator=locators.InputByLabelLocator(label=label),
        ).get_value()

    def execute_javascript(self, script: str, *args):
        """Execute simple javascript.

        Args:
            script: JavaScript code as a string object.
            *args: Any applicable arguments for your JavaScript.

        """
        self.webdriver.execute_script(script, *args)

    def switch_to_default(self):
        """Switch webdriver's focus to default content."""
        self.webdriver.switch_to.default_content()

    def switch_to_iframe(self, locator: locators.Locator):
        """Switch webdriver's focus to iframe.

        Args:
            locator: Instance of a class to locate the element in the browser.

        """
        self.webdriver.switch_to.frame(self._get_element(locator))

    @contextmanager
    def iframe_switcher_manager(self, locator: locators.Locator):
        """Context manager for interacting with iframes.

        Args:
            locator: Instance of a class to locate the element in the browser.

        """
        self.switch_to_iframe(locator=locator)
        yield
        self.switch_to_default()
