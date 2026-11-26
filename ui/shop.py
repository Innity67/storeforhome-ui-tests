import logging
import re
from contextlib import contextmanager
from dataclasses import dataclass
from decimal import Decimal
from urllib.parse import urlsplit
from uuid import uuid4

from playwright.sync_api import Locator, Page, expect

from ui.base import StorePage, money


logger = logging.getLogger("storeforhome")


@contextmanager
def cart_response(page: Page, *methods: str):
    logger.debug("Ожидаем ответ корзины на %s", "/".join(methods))
    with page.expect_response(
        lambda response: response.request.method in methods
        and urlsplit(response.url).path == "/front_api/cart.json"
    ) as pending:
        yield

    response = pending.value
    if not response.ok:
        raise AssertionError(f"Магазин не подтвердил обновление корзины (HTTP {response.status})")


def expect_price(element: Locator, value: Decimal):
    whole, cents = f"{value:.2f}".split(".")
    digits = r"\s*".join(whole)
    fraction = rf"(?:[,.]{cents})?" if cents == "00" else rf"[,.]{cents}"
    expect(element).to_have_text(
        re.compile(rf"^\s*{digits}{fraction}\s*(?:руб\.?|₽|р\.?)?\s*$", re.I)
    )


@dataclass(frozen=True)
class Product:
    name: str
    variant_id: str
    price: Decimal


class CatalogPage(StorePage):
    def find_product(self):
        self.open("/")
        search = self.page.locator('form[action="/search"] input[name="q"]:visible')
        expect(search).to_have_count(1)
        search.fill(self.settings.search)
        search.press("Enter")
        self.page.wait_for_url("**/search?**", wait_until="domcontentloaded")
        result = self.page.locator('form[data-product-id] a[itemprop="url"]').filter(
            has_text=self.settings.product
        )
        expect(result).to_have_count(1)
        expect(result).to_have_attribute("href", self.settings.product_path)
        result.click()


class ProductPage(StorePage):
    def add_one(self) -> Product:
        form = self.page.locator("form[data-main-form]")
        expect(form.locator("h1.product-title")).to_have_text(self.settings.product)
        expect(form.locator(".js-product-available")).to_contain_text("В наличии")
        price = money(form.locator(".js-product-price").inner_text())
        variant = form.locator('input[name="variant_id"]').input_value()
        if price <= 0 or not variant:
            raise AssertionError("У товара должна быть положительная цена и выбранный вариант")
        with cart_response(self.page, "PATCH"):
            form.locator("[data-item-add]:visible").click()
        badge = self.page.locator(".js-user_icons-icon-cart:visible .js-bage-cart").first
        expect(badge).to_have_text("1")
        return Product(self.settings.product, variant, price)


class CartPage(StorePage):
    @property
    def root(self):
        return self.page.locator("#insales-section-cart")

    @property
    def rows(self):
        return self.root.locator(".cart-item")

    def visit(self):
        self.open("/cart_items")
        expect(self.root).to_be_visible()

    def verify_empty(self):
        if self.rows.count():
            raise AssertionError("В корзине уже есть товары. Проверьте предусловие выделенного аккаунта")
        expect(self.root.locator(".popup--empty")).to_contain_text("В вашей корзине пока пусто")

    def remove_test_product(self):
        # После входа сохранённая корзина подгружается асинхронно.
        with cart_response(self.page, "GET"):
            self.visit()
        self.open(f"/cart_items?cart_view={uuid4().hex}")
        target = self.rows.filter(has=self.page.locator(f'a[href="{self.settings.product_path}"]'))
        if target.count():
            self.root.locator("form[data-cart-form-inited]").wait_for(state="attached")
            with cart_response(self.page, "PATCH"):
                target.locator("[data-item-delete]").click()
            expect(target).to_have_count(0)
            self.open(f"/cart_items?cart_view={uuid4().hex}")
        self.verify_empty()

    def verify_item(self, product: Product, quantity: int):
        expect(self.rows).to_have_count(1)
        expect(self.rows.locator(".cart-item-title a")).to_have_text(product.name)
        control = self.rows.locator(f'input[name="cart[quantity][{product.variant_id}]"]')
        expect(control).to_have_value(str(quantity))
        expect_price(self.rows.locator(".js-cart-item-sale_price"), product.price)
        expect_price(self.rows.locator(".js-cart-item-total_price"), product.price * quantity)
        expect_price(self.root.locator(".js-cart-order-total_price:visible"), product.price * quantity)

    def increment(self, product: Product):
        self.root.locator("form[data-cart-form-inited]").wait_for(state="attached")
        # Обработчик InSales сравнивает новое количество с загруженной
        # корзиной. Пока она пуста, клик может изменить только поле ввода.
        selector = '#insales-section-cart .cart-item [data-quantity-change="1"]'
        self.page.wait_for_function(
            """({selector, variant}) => {
                const counter = document.querySelector(selector)?.closest('[data-quantity]')?.Quantity;
                const lines = window.InsalesCommonCart?.order?.order_lines;
                return Boolean(counter && lines?.some(line => String(line.id) === variant && Number(line.quantity) === 1));
            }""",
            arg={"selector": selector, "variant": product.variant_id},
            timeout=self.settings.timeout,
        )
        self.page.locator(selector).click()

    def go_to_checkout(self):
        self.root.locator("[data-cart-submit]").click()
        self.page.wait_for_url("**/new_order**", wait_until="domcontentloaded")
