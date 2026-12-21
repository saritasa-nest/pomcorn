# Version history

We follow [Semantic Versions](https://semver.org/).

## Unreleased

- Add `sync-version` pre-commit hook, which checks the latest release in
  `CHANGELOG.md`: sets today's date if release date is missing, reports
  invalid date or date earlier than previous release one, and syncs project
  version in `pyproject.toml` with the latest released version.
- Add support for pages without base URL: `Page.APP_ROOT` is now optional
  (`None` by default), so pages without known base URL (e.g. third-party auth
  pages) can be initialized without `APP_ROOT = ""` workaround. Navigation
  methods that require application root (`open`, `open_from_url`,
  `navigate_relative`) raise `ValueError` with clear message if it is not
  specified.
- **Breaking change**: remove `app_root` argument and attribute from `WebView`
  and `Component` classes, it is now available only in `Page`. Use
  `component.page.app_root` instead of `component.app_root`.
- Rework `Page.open` signature to accept `*args, **kwargs` and delegate to
  `open_from_url` with `path="/"`. `open_from_url` now also passes positional
  arguments to page initialization. This allows overriding `open` in
  subclasses with custom signature without disabling mypy checks.

## 0.12.0 (28.10.26)

- Add `WebView.wait_until_locator_invisible_with_delay` (accepts element or
  locator) and `wait_until_invisible_with_delay` to `PomcornElement` and
  `Component` to wait for transient elements (loading spinners, progress
  bars, etc.) that may not appear immediately after the triggering action.

  The method waits for the element to appear within `appearance_timeout`
  seconds (by default, `WebView.appearance_timeout`, which can be overridden
  in subclasses), and if it appears, waits until it becomes invisible.
  If the element doesn't appear, execution continues without error.

## 0.11.0 (03.09.26)

- Upgrade project/package manager from poetry to [UV](https://docs.astral.sh/uv/).
- Update project maintainers.
- Update docs system from Sphinx to [MkDocs](http://www.mkdocs.org).
- Manually sync with [Saritasa Python Boilerplate](https://github.com/saritasa-nest/saritasa-python-boilerplate-open-source).
- Rename typevar `TLocator` to `TLocator_co` to reflect it's covariance.
- Fix failed checks after boilerplate syncing.

## 0.10.3 (08.04.26)

- Extend `DataTestIdLocator` arguments with `exact` parameter to specify
  whether to use exact match or contains match for `data-testid` attribute.
- Remove `test_search` after issues with captcha bypassing.
- Extend `PomcornElement.click()` arguments with `center_element` parameter
  to specify whether to scroll to element before click.

  By default, webdriver scrolls to element before clicking if the element container
  not in screen space or behind of `header/footer` elements, but in some cases element
  can be inside screen space but overlapped by another element (e.g. by custom header/footer
  that made using `div` tags) and at that case we might need to use pomcorn custom scroll
  method which scrolling to element until it will be in center of screen.

## 0.10.2 (24.11.25)

- Update Component's `init_element` and `init_elements` methods

  They now use `self.page.{method name}` instead of `super().{method name}`.
  This should help in cases where it is necessary to override `PomcornElement`.
  Now it is possible via overriding `Page.init_element / Page.init_elements` methods.

## 0.10.1 (31.10.25)

- Add auto publishing releases to PyPI via GitHub Actions

## 0.10.0 (21.10.25)

- Add timeout argument for all wait methods to add ability to change default
  wait timeout for specific cases
- Extend `get_item_by_text` method with `exact` parameter (03.07.25)

## 0.9.3 (22.05.25)

- Extend `/` and `//` operations to support combining `XPathLocator` with raw `str` queries
- Fix typo in README

## 0.9.2 (07.05.25)

- Fix mistake with `CONTROL` and `COMMAND` in `PomcornElement.clear`

## 0.9.1 (05.05.25)

- Fix `PomcornElement.clear` method: remove redundant string and add passing
  `only_visible` argument to `send_keys`

## 0.9.0 (17.04.25)

- Add xpath expressions and locator object support for square brackets of
  `XPathLocator`

## 0.8.7 (20.03.25)

- Add `InputInLabelLocator` to locators.\_\_init\_\_

## 0.8.6 (13.03.25)

- Replace isort, black, flake with Ruff
- Replace error message handling via try-except block in wait methods with built-in
  selenium's message attribute of the `wait.until` method.

### Backwards incompatible changes in 0.8.6

- Remove custom errors. Custom errors were used only in `wait.until` that wrapped try-except block.
  Since the error message can be set directly in `wait.until`, these errors have been removed.

## 0.8.5 (10.02.25)

- Add ability to get related xpath locators by index for `XPathLocator`

## 0.8.4 (30.01.25)

- Add escaping single and double quotes in the: `ElementWithTextLocator`,
  `InputInLabelLocator`, `InputByLabelLocator`, `TextAreaByLabelLocator`.
- Add escaping single and double quotes in the `get_item_by_text` method of
  the `ListComponent`

## 0.8.3 (20.12.24)

- Rename `__parameters__` in `ListComponent` to `__generic__parameters`
  to avoid problems with Python build-in functions

## 0.8.2 (19.12.24)

- Add ability to specify `TypeAlias` as `_item class` and use
  `ListComponent` as a parameterized type

## 0.8.1 (25.11.24)

- Improve getting `item class` from first `ListComponent` generic variable.
  There were several cases where this didn't work correctly (for multiple generic variables
  and inheritance). Examples of such cases are presented in [this PR](https://github.com/saritasa-nest/pomcorn/pull/98#issuecomment-2485811259).

**Warning**: The `item_class` class attribute was removed.

## 0.8.0 (05.07.24)

- Add ability to not specify `item_class` in `ListComponent`. Instead, it
  will be automatically filled with value passed in `Generic[ListItemType]`.

**Warning**: The `item_class` specification is still available, but it is
deprecated and will be removed soon.

## 0.7.5

- Remove redundant call of `scroll_to` in `PomcornElement.click()`.
  This is redundant, as webdriver by default scrolls to element before click ([docs](https://www.w3.org/TR/webdriver2/#element-click)).

## 0.7.4

- Improve `Page.click_on_page()` method to click the page coordinates instead
  of offset relative to  current mouse position

## 0.7.3

- Add ability to not specify `app_root` in `Page.open_from_url()` as in `Page.open()`

## 0.7.2

- Improve `Page.click_on_page()` method to click on <html> tag
- Improve `Page.open_from_url()` to support kwargs
- Fix `\` related problems in `Page._get_full_relative_url()`

## 0.7.1

- Add ability to `Element` to specify simple and relative locators using the
  `locator` or `relative_locator` arguments, as in [Component.init_element](https://github.com/saritasa-nest/pomcorn/blob/main/pomcorn/component.py).
- Fix some possible xpath errors depending on empty locators queries and
  brackets.

## 0.7.0

- Update diagrams with [mermaid](https://mermaid.js.org/intro/)
- Add invocation **inv docs.serve** to run docs on localhost
- Add auto-scroll to element before click
- Add page class name to `PageDidNotLoadedError`
- Add method `contains()` to `XPathLocator` for search by contained text

### Backwards incompatible changes in 0.7.0

- Remove simple `Component` class
- Rename `ComponentWithBaseLocator` to `Component`

- Rename `Element` class to `PomcornElement`
- Add descriptor `Element` to simplify adding element-attributes to **Pages**
  and **Components**

## 0.6.0

### Backwards incompatible changes in 0.6.0

- Updating the `Page.click_on_page` method: now it clicks on (1, 1) page
  coordinates, because clicking on the html tag was done in the center of the
  page, which led to unexpected situations
- `InputByLabelLocator` is split into `InputByLabelLocator` (for non-nested
  case) and `InputInLabelLocator` (for nested case)

## 0.5.0

- Add ability to specify `base_locator` for `ComponentWithBaseLocator` as a
  class attribute, so as not to override `__init__` (Issue: [#34](https://github.com/saritasa-nest/pomcorn/issues/34))
- Add ability to specify `base_item_locator` via `item_locator` and
  `relative_item_locator` attributes for `ListComponent` to avoid
  overriding `property` each time and simplify creation of nested items
  locators

## 0.4.0

- Add `|` (or) operator for XPathLocators
- Add `Page.click_on_page` method
- Add recommendation for use keyword when specifying the `locator` argument
  in `init_element` and `init_elements` methods whenever possible to be
  consistent with the method of the same name in `ComponentWithBaseLocator`
- Improve `WebView.scroll_to()`

## 0.3.1

- Fix type hints after [update Selenium](https://github.com/SeleniumHQ/selenium/commit/10adfe88a2b2870e3e61546b9e2a9233c9f74657)

## 0.3.0

### Backwards incompatible changes in 0.3.0

- Update `InputByLabelLocator` from a single-level to a nested implementation

## 0.2.0

### Backwards incompatible changes in 0.2.0

- Replace `is_loaded` property to `check_page_is_loaded` method

## 0.1.0

- Init release
