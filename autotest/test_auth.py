import allure
import pytest

from core.config import login_data, required
from core.reporting import step
from ui.account import AccountPage, LoginPage


pytestmark = [pytest.mark.auth, allure.feature("Авторизация")]


@allure.title("{case_id} · Успешный вход")
@pytest.mark.parametrize("case_id,identifier", [
    pytest.param("ТК-01-email", "email", id="ТК-01-email"),
    pytest.param("ТК-02-phone", "phone", id="ТК-02-phone"),
])
def test_successful_login(page, settings, case_id, identifier):
    login = LoginPage(page, settings)
    account = AccountPage(page, settings)
    with step("Войти через форму покупателя"):
        login.visit()
        login.submit(*login_data(identifier, "valid"))
    with step("Проверить владельца кабинета и сохранение сессии после обновления"):
        account.verify_session(required("EMAIL"))
        page.reload(wait_until="domcontentloaded")
        account.verify_session(required("EMAIL"))


# The first column supplies the report ID. Other columns describe data sources.
CASES = [
    ("ТК-03-email", "email", "wrong", "rejected"),
    ("ТК-03-phone", "phone", "wrong", "rejected"),
    ("ТК-04-email", "unknown_email", "valid", "rejected"),
    ("ТК-04-phone", "unknown_phone", "valid", "rejected"),
    ("ТК-05-empty-both", "empty", "empty", "both_empty"),
    ("ТК-06-empty-login", "empty", "valid", "empty_login"),
    ("ТК-07-email", "email", "empty", "empty_password"),
    ("ТК-07-phone", "phone", "empty", "empty_password"),
    ("ТК-09-email-format", "bad_email", "valid", "rejected"),
    ("ТК-09-phone-format", "bad_phone", "valid", "rejected"),
]


@allure.title("{case_id} · Отказ во входе")
@pytest.mark.parametrize("case_id,identifier,password_key,reason", CASES, ids=[c[0] for c in CASES])
def test_rejected_login(page, settings, case_id, identifier, password_key, reason):
    login = LoginPage(page, settings)
    with step("Заполнить форму тестовым набором и попытаться войти"):
        login.visit()
        login.submit(*login_data(identifier, password_key))
    with step("Проверить сообщение или валидацию обязательного поля"):
        login.verify_rejection(reason)
    with step("Убедиться, что профиль по-прежнему требует входа"):
        login.verify_guest()
