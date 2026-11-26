import logging
from contextlib import contextmanager
from urllib.parse import urlsplit

import allure
from playwright.sync_api import Error, Page

logger = logging.getLogger("storeforhome")


@contextmanager
def step(title: str):
    logger.info(title)
    with allure.step(title):
        try:
            yield
        except AssertionError as exc:
            # A Playwright assertion on a missing element can append an ARIA
            # snapshot of the entire checkout, including saved contact details.
            message = str(exc).splitlines()[0]
            raise AssertionError(f"{title}. {message}") from None
        except Error as exc:
            action = str(exc).split(":", 1)[0]
            raise AssertionError(f"{title}. Ошибка Playwright при {action}") from None


def attach_failure(page: Page | None, phase: str):
    logger.error("Сбой на этапе %s", phase)
    reason = "Браузерная страница недоступна"
    if page is not None and not page.is_closed():
        path = urlsplit(page.url).path
        # Crop to a public storefront block. Private profile/contact content stays
        # outside the image, even when the error occurs on a checkout page.
        if path.startswith("/client_account/"):
            target = page.locator('form.co-form--login:visible')
        elif path == "/new_order":
            target = page.locator(".co-basket:visible")
        elif path == "/cart_items":
            target = page.locator("#insales-section-cart")
        else:
            target = page.locator("h1:visible")
        try:
            if target.count() == 1 and target.is_visible():
                shot = target.screenshot(
                    mask=[target.locator("input, textarea, select, iframe, a[href^='mailto:'], a[href^='tel:']")],
                    animations="disabled", timeout=3000,
                )
                allure.attach(shot, "Место сбоя", allure.attachment_type.PNG)
                return
            reason = "На этой странице отсутствует безопасная для снимка область"
        except Error:
            reason = "Браузер не смог снять безопасную область страницы"
    logger.warning(reason)
    allure.attach(reason, "Причина отсутствия снимка", allure.attachment_type.TEXT)
