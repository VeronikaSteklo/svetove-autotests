"""Сквозной сценарий до формы оформления заказа. Отправка заказа не выполняется на production."""

import allure
import pytest
from urllib.parse import urlparse
from core.config import settings
from ui.pages.login_page import LoginPage
from ui.pages.catalog_page import CatalogPage
from ui.pages.product_page import ProductPage
from ui.pages.cart_page import CartPage
from ui.pages.checkout_page import CheckoutPage


@allure.epic("Svetove — UI-автоматизация")
@allure.feature("Сквозной сценарий покупки")
@pytest.mark.e2e
def test_e2e_login_catalog_product_cart_checkout(page):
    allure.dynamic.title("E2E-001 — Вход, выбор люстры, корзина и переход к оформлению")

    if not settings.test_user_login or not settings.test_user_password:
        pytest.skip(
            "Для сквозного сценария создай отдельный аккаунт "
            "и заполни TEST_USER_LOGIN/TEST_USER_PASSWORD в .env"
        )

    with allure.step("1. Авторизация тестового пользователя"):
        login = LoginPage(page)
        login.open_login()
        login.fill_credentials(settings.test_user_login, settings.test_user_password)
        login.submit()

        assert not login.form_is_visible(), "Не удалось войти в тестовый аккаунт"

    with allure.step("2. Открыть каталог хрустальных люстр"):
        catalog = CatalogPage(page)
        catalog.open_catalog()

        assert catalog.heading.is_visible(), "Не удалось открыть каталог хрустальных люстр"

    with allure.step("3. Найти и открыть выбранный товар"):
        product = ProductPage(page)

        search_input = page.locator("input.search-block__input:visible").first

        product_opened = False

        if search_input.count() > 0:
            search_input.fill(product.PRODUCT_TITLE)
            search_input.press("Enter")
            page.wait_for_load_state("domcontentloaded")

            result_link = (
                page.locator(f'a[href*="{settings.product_path}"]')
                .filter(has_text=product.PRODUCT_TITLE)
                .first
            )

            try:
                result_link.wait_for(state="visible", timeout=5000)
                result_link.click()
                page.wait_for_load_state("domcontentloaded")
                product_opened = True
            except Exception:
                pass

        if not product_opened:
            product.open_product()

        product.heading.wait_for(state="visible", timeout=15000)

        assert product.heading.is_visible(), "Карточка выбранной люстры не открылась"

    with allure.step("4. Добавить товар в корзину"):
        product.add_to_cart()

    with allure.step("5. Проверить содержимое корзины"):
        cart = CartPage(page)
        cart.open_cart()

        assert cart.contains_product(
            product.PRODUCT_TITLE
        ), "Выбранная люстра не появилась в корзине"

    with allure.step("6. Перейти к оформлению заказа"):
        opened = cart.open_checkout()

        assert opened, "Не найдена кнопка перехода к оформлению заказа"

        checkout = CheckoutPage(page)

        assert checkout.looks_like_checkout(), "Форма оформления заказа не распознана"

    with allure.step("7. Проверить безопасный режим"):
        host = urlparse(settings.base_url).hostname or ""

        is_production = host == "svetove.ru" or host.endswith(".svetove.ru")

        if settings.allow_order_submission and not is_production:
            checkout.submit_order()
        else:
            allure.attach(
                "Проверка завершена на форме оформления заказа. " "Отправка заказа не выполнялась.",
                name="Безопасная остановка",
                attachment_type=allure.attachment_type.TEXT,
            )
