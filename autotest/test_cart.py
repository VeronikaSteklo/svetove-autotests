import allure
import pytest

from ui.pages.login_page import LoginPage
from ui.pages.product_page import ProductPage
from ui.pages.cart_page import CartPage
from core.config import settings


@allure.epic("Svetove — UI-автоматизация")
@allure.feature("Корзина")
@pytest.mark.smoke
def test_add_product_to_cart(page):
    allure.dynamic.title("CART-001 — Добавление люстры в корзину")

    if not settings.test_user_login or not settings.test_user_password:
        pytest.skip("Заполни TEST_USER_LOGIN и TEST_USER_PASSWORD в .env")

    login = LoginPage(page)
    login.open_login()
    login.fill_credentials(settings.test_user_login, settings.test_user_password)
    login.submit()

    assert not login.form_is_visible(), "После отправки формы авторизации она всё ещё отображается"
    assert "authorize=yes" not in page.url, "Сайт не подтвердил переход после авторизации"

    product = ProductPage(page)
    product.open_product()
    product.add_to_cart()

    cart = CartPage(page)
    cart.open_cart()

    assert cart.contains_product(
        product.PRODUCT_TITLE
    ), "После добавления товар не найден в корзине"
    assert not cart.is_empty(), "Корзина отображается пустой"
