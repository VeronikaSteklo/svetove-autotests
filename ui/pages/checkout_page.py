"""Page Object оформления заказа. Отправка заказа на production запрещена."""
from urllib.parse import urlparse
import re
from playwright.sync_api import Page
from core.config import settings
from ui.pages.base_page import BasePage


class CheckoutPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def looks_like_checkout(self) -> bool:
        body = self.body_text().lower()
        markers = ("оформление заказа", "получатель", "способ доставки", "способ оплаты")
        has_form = self.page.locator("form").count() > 0
        return has_form and any(marker in body for marker in markers)

    def _fill_first_available(self, selectors: list[str], value: str, field_name: str) -> None:
        for selector in selectors:
            matches = self.page.locator(selector)
            for index in range(matches.count()):
                field = matches.nth(index)
                if field.is_visible() and field.is_enabled():
                    field.fill(value)
                    return
        raise AssertionError(f"Не удалось найти поле checkout для значения {field_name}")

    def submit_order(self) -> None:
        """Заполнить форму и отправить заказ только на отдельном тестовом стенде."""
        host = urlparse(settings.base_url).hostname or ""
        if host == "svetove.ru" or host.endswith(".svetove.ru"):
            raise RuntimeError("Автоматическая отправка реального заказа на production Svetove заблокирована.")
        if not settings.allow_order_submission:
            raise RuntimeError("Отправка заказа отключена. ALLOW_ORDER_SUBMISSION=true задаётся только для тестового стенда.")
        required = {
            "ORDER_CUSTOMER_NAME": settings.order_customer_name,
            "ORDER_PHONE": settings.order_phone,
            "ORDER_EMAIL": settings.order_email,
            "ORDER_ADDRESS": settings.order_address,
        }
        missing = [key for key, value in required.items() if not value]
        if missing:
            raise RuntimeError("Не заполнены тестовые данные: " + ", ".join(missing))

        self._fill_first_available(
            ['input[name*="name" i]', 'input[name*="fio" i]', 'input[placeholder*="имя" i]', 'input[placeholder*="фио" i]'],
            settings.order_customer_name,
            "ORDER_CUSTOMER_NAME",
        )
        self._fill_first_available(
            ['input[type="tel"]', 'input[name*="phone" i]', 'input[placeholder*="телефон" i]'],
            settings.order_phone,
            "ORDER_PHONE",
        )
        self._fill_first_available(
            ['input[type="email"]', 'input[name*="email" i]', 'input[placeholder*="e-mail" i]'],
            settings.order_email,
            "ORDER_EMAIL",
        )
        self._fill_first_available(
            ['input[name*="address" i]', 'textarea[name*="address" i]', 'input[placeholder*="адрес" i]', 'textarea[placeholder*="адрес" i]'],
            settings.order_address,
            "ORDER_ADDRESS",
        )

        form = self.page.locator("form").last
        submit = form.locator('button[type="submit"], input[type="submit"]').first
        if submit.count() == 0:
            submit = self.page.get_by_role("button", name=re.compile(r"оформить заказ|подтвердить заказ|заказать", re.I)).last
        if submit.count() == 0:
            raise AssertionError("Не найдена кнопка отправки заказа на тестовом стенде")
        submit.click()
        confirmation = self.page.get_by_text(
            re.compile(r"спасибо.*заказ|заказ.*(оформлен|создан|принят)|номер заказа", re.I)
        ).first
        confirmation.wait_for(state="visible", timeout=settings.navigation_timeout_ms)
