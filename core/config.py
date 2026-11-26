"""Загрузка настроек проекта из переменных окружения и .env."""
from dataclasses import dataclass
from pathlib import Path
import os
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "да"}


@dataclass(frozen=True)
class Settings:
    base_url: str = os.getenv("BASE_URL", "https://svetove.ru").rstrip("/")
    catalog_path: str = os.getenv("CATALOG_PATH", "/catalog/khrustalnye-lyustry/")
    product_path: str = os.getenv("PRODUCT_PATH", "/catalog/product/163674/")
    cart_path: str = os.getenv("CART_PATH", "/personal/cart/")
    auth_query: str = os.getenv("AUTH_QUERY", "?authorize=yes")
    browser: str = os.getenv("BROWSER", "chromium").lower()
    headless: bool = _as_bool(os.getenv("HEADLESS"), True)
    timeout_ms: int = int(os.getenv("TIMEOUT_MS", "15000"))
    navigation_timeout_ms: int = int(os.getenv("NAVIGATION_TIMEOUT_MS", "30000"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO").upper()
    test_user_login: str = os.getenv("TEST_USER_LOGIN", "").strip()
    test_user_password: str = os.getenv("TEST_USER_PASSWORD", "")
    allow_order_submission: bool = _as_bool(os.getenv("ALLOW_ORDER_SUBMISSION"), False)
    order_customer_name: str = os.getenv("ORDER_CUSTOMER_NAME", "").strip()
    order_phone: str = os.getenv("ORDER_PHONE", "").strip()
    order_email: str = os.getenv("ORDER_EMAIL", "").strip()
    order_address: str = os.getenv("ORDER_ADDRESS", "").strip()

    @property
    def catalog_url(self) -> str:
        return f"{self.base_url}{self.catalog_path}"

    @property
    def product_url(self) -> str:
        return f"{self.base_url}{self.product_path}"

    @property
    def cart_url(self) -> str:
        return f"{self.base_url}{self.cart_path}"

    @property
    def auth_url(self) -> str:
        return f"{self.catalog_url}{self.auth_query}"


settings = Settings()
