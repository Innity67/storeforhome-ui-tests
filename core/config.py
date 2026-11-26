import os
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv


def setting(name: str, default: str = "") -> str:
    return os.environ.get(f"SFH_{name}", default).strip()


def required(name: str) -> str:
    value = setting(name)
    if not value or value == "replace_with_local_password":
        raise RuntimeError(f"Заполните SFH_{name} в локальном .env")
    return value


@dataclass(frozen=True)
class Settings:
    base_url: str
    timeout: int
    navigation_timeout: int
    search: str
    product: str
    product_path: str

    @classmethod
    def load(cls, base_url: str | None = None):
        load_dotenv(Path(__file__).resolve().parents[1] / ".env", encoding="utf-8-sig")
        return cls(
            (base_url or setting("BASE_URL", "https://storeforhome.ru")).rstrip("/"),
            int(setting("TIMEOUT_MS", "15000")),
            int(setting("NAVIGATION_MS", "45000")),
            setting("SEARCH", "Bellamy"),
            setting("PRODUCT", "Стул Bellamy букле молочный"),
            setting("PRODUCT_PATH", "/product/stul-bellamy-bukle-molochnyy"),
        )


def login_data(identifier: str, password: str) -> tuple[str, str]:
    # pytest and Allure receive only the keys, never these resolved values.
    if identifier in ("email", "phone", "unknown_phone"):
        login = required(identifier.upper())
    elif identifier == "unknown_email":
        login = f"sfh-{uuid4().hex}@example.invalid"
    else:
        login = {"empty": "", "bad_email": "user@@ex", "bad_phone": "+7 123"}[identifier]
    if password == "valid":
        secret = required("PASSWORD")
    elif password == "wrong":
        secret = uuid4().hex
    else:
        secret = ""
    return login, secret
