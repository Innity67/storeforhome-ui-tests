from playwright.sync_api import expect

from core.config import required, setting
from ui.base import BaseElement, StorePage, money
from ui.shop import Product, expect_price


class CheckoutPage(StorePage):
    def prepare_pickup(self):
        form = self.page.locator("#insales-section-checkout")
        pickup = form.locator("label.co-delivery_method:visible").filter(
            has_text="Самовывоз со склада в Москве"
        )
        pickup.click()
        expect(pickup.locator('input[type="radio"]')).to_be_checked()
        for field, source in [("client_name", "NAME"), ("client_phone", "PHONE"), ("client_email", "EMAIL")]:
            control = form.locator(f"#{field}:visible")
            if control.count() and not control.input_value().strip():
                value = setting("NAME", "Тестовый покупатель") if source == "NAME" else required(source)
                BaseElement(control).fill_private(value or "Тестовый покупатель")
        payment = form.locator("label.co-payment_method:visible").filter(
            has_text="Оплата картой любого банка через Яндекс Пэй"
        )
        payment.click()
        expect(payment.locator('input[type="radio"]')).to_be_checked()

    def verify_ready(self, product: Product):
        item = self.page.locator(".co-basket_item")
        expect(item).to_have_count(1)
        expect(item.locator(".co-basket_item-description")).to_have_text(product.name)
        expect(item.locator(".co-basket_item-count")).to_have_text("1")
        expect_price(item.locator(".co-basket_item-price"), product.price)
        expect_price(self.page.locator("#items_price"), product.price)
        delivery = money(self.page.locator("#delivery_price").inner_text())
        expect_price(self.page.locator("#total_price"), product.price + delivery)
        confirm = self.page.locator("#create_order")
        expect(confirm).to_be_visible()
        expect(confirm).to_have_text("Подтвердить заказ", ignore_case=True)
        expect(confirm).to_be_enabled()
