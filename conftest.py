import logging

import pytest
from playwright.sync_api import expect

from core.config import Settings, setting
from core.reporting import attach_failure


@pytest.fixture(scope="session")
def settings(pytestconfig):
    config = Settings.load(pytestconfig.getoption("--base-url") or pytestconfig.getini("base_url"))
    logging.getLogger("storeforhome").setLevel(setting("LOG_LEVEL", "INFO").upper())
    expect.set_options(timeout=config.timeout)
    return config


@pytest.fixture(scope="session")
def base_url(settings):
    return settings.base_url


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "locale": "ru-RU", "viewport": {"width": 1440, "height": 900}}


@pytest.fixture(autouse=True)
def configure_page(page, settings):
    page.set_default_timeout(settings.timeout)
    page.set_default_navigation_timeout(settings.navigation_timeout)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    report = (yield).get_result()
    if report.failed:
        attach_failure(item.funcargs.get("page"), report.when)
