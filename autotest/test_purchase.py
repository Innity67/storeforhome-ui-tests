import allure
import pytest

from core.config import login_data, required
from core.reporting import step
from ui.account import AccountPage, LoginPage
from ui.checkout import CheckoutPage
from ui.shop import CartPage, CatalogPage, ProductPage


@pytest.mark.cart
@allure.title("ТК-27 · Пересчёт корзины с одной до двух единиц")
def test_cart_quantity(page, settings):
    cart = CartPage(page, settings)
    card = ProductPage(page, settings)
    with step("Открыть пустую гостевую корзину"):
        cart.visit()
        cart.verify_empty()
    with step("Добавить одну единицу и сверить вариант и цену"):
        card.open(settings.product_path)
        product = card.add_one()
        cart.visit()
        cart.verify_item(product, 1)
    with step("Нажать плюс и проверить количество, сумму строки и итог корзины"):
        cart.increment(product)
        cart.verify_item(product, 2)


@pytest.fixture
def account_cart(page, settings):
    login = LoginPage(page, settings)
    with step("Войти под тестовым покупателем и проверить профиль"):
        login.visit()
        login.submit(*login_data("email", "valid"))
        AccountPage(page, settings).verify_session(required("EMAIL"))

    cart = CartPage(page, settings)
    with step("Подготовить пустую корзину тестового покупателя"):
        cart.remove_test_product()

    yield cart

    with step("Удалить тестовый товар после сценария"):
        cart.remove_test_product()


@pytest.mark.e2e
@allure.title("E2E-01 · Покупка до подтверждения заказа")
@allure.description("ТК-25, ТК-31 и часть ТК-36. Последняя проверка выполняется перед отправкой заказа.")
def test_purchase_until_confirmation(page, settings, account_cart):
    with step("Найти модель в каталоге и открыть выбранный вариант"):
        CatalogPage(page, settings).find_product()
    with step("Добавить товар и проверить содержимое корзины"):
        product = ProductPage(page, settings).add_one()
        account_cart.visit()
        account_cart.verify_item(product, 1)
    with step("Перейти к оформлению, выбрать самовывоз и оплату картой"):
        account_cart.go_to_checkout()
        checkout = CheckoutPage(page, settings)
        checkout.prepare_pickup()
    with step("Проверить состав, итог и доступность кнопки подтверждения"):
        checkout.verify_ready(product)
