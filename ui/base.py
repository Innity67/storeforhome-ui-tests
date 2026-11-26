import logging
import re
from decimal import Decimal

from playwright.sync_api import Error, Locator, Page

from core.config import Settings


class BaseElement:
    def __init__(self, locator: Locator):
        self.locator = locator

    def fill_private(self, value: str):
        try:
            self.locator.fill(value)
        except Error:
            # Playwright call logs can include the value passed to fill().
            raise AssertionError("Не удалось заполнить поле формы") from None


class StorePage:
    def __init__(self, page: Page, settings: Settings):
        self.page = page
        self.settings = settings

    def open(self, path: str):
        logging.getLogger("storeforhome").debug("Переход к странице %s", path)
        response = self.page.goto(self.settings.base_url + path, wait_until="domcontentloaded")
        if response is None or not response.ok:
            status = response.status if response else "нет ответа"
            raise AssertionError(f"Не удалось открыть страницу магазина (HTTP {status})")


def money(text: str) -> Decimal:
    amount = re.fullmatch(r"\s*([\d\s]+(?:[.,]\d{1,2})?)\s*(?:руб\.?|₽|р\.?)?\s*", text, re.I)
    if not amount:
        raise AssertionError("Не удалось прочитать сумму в рублях")
    return Decimal("".join(amount[1].split()).replace(",", "."))
