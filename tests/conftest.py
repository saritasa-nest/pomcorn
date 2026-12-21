import pytest

from pomcorn import Page


@pytest.fixture
def fake_page() -> Page:
    """Prepare fake page object for run tests without browser."""
    return Page(webdriver=None)  # type: ignore
