import re

from playwright.sync_api import expect

from ui.base import BaseElement, StorePage


class LoginPage(StorePage):
    @property
    def form(self):
        return self.page.locator('form[action="/client_account/session"]')

    def visit(self):
        self.open("/client_account/login")
        expect(self.form).to_be_visible()

    def submit(self, login: str, password: str):
        BaseElement(self.form.locator("#email")).fill_private(login)
        BaseElement(self.form.locator("#password")).fill_private(password)
        self.form.locator('button[type="submit"]').click()

    def verify_rejection(self, reason: str):
        expect(self.form).to_be_visible()
        if reason == "rejected":
            expect(self.page.locator(".co-notice--danger")).to_have_text(
                "Сочетание логина и пароля не подходит"
            )
            return
        for field in {"empty_login": ["email"], "empty_password": ["password"],
                      "both_empty": ["email", "password"]}[reason]:
            control = self.form.locator(f"#{field}")
            expect(control).to_have_js_property("willValidate", True)
            if not control.evaluate("e => e.validity.valueMissing && !!e.validationMessage"):
                raise AssertionError(f"Браузер не указал обязательность поля {field}")

    def verify_guest(self):
        self.open("/client_account/contacts")
        expect(self.form).to_be_visible()


class AccountPage(StorePage):
    def verify_session(self, email: str):
        self.page.wait_for_url(re.compile(r"/client_account/(?:orders|contacts)(?:[/?#]|$)"),
                               wait_until="domcontentloaded")
        self.open("/client_account/contacts")
        field = self.page.locator('input[name="client[email]"]:visible')
        expect(field).to_be_visible()
        if field.input_value().strip().casefold() != email.strip().casefold():
            raise AssertionError("Email в профиле отличается от email тестового аккаунта")
