from core.reporting import step
from ui.base import BaseElement


def test_masked_login_failure(page):
    url = "https://demo-store.invalid/client_account/login"
    page.route(
        url,
        lambda route: route.fulfill(
            content_type="text/html; charset=utf-8",
            body="""
                <meta charset="utf-8">
                <form class="co-form--login" style="padding: 24px; width: 420px; font: 16px sans-serif">
                    <h1>Демонстрация формы входа</h1>
                    <p><label>Email <input id="email" type="email"></label></p>
                    <p><label>Пароль <input id="password" type="password"></label></p>
                    <button type="button">Войти</button>
                </form>
            """,
        ),
    )
    page.goto(url)
    form = page.locator("form")
    with step("Ввести демонстрационные данные"):
        BaseElement(form.locator("#email")).fill_private("defense-demo@example.invalid")
        BaseElement(form.locator("#password")).fill_private("DEMO-ONLY-9f4c73")
    with step("Вызвать контролируемую ошибку заполнения"):
        BaseElement(form.locator("button")).fill_private("DEMO-ONLY-9f4c73")
