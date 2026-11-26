"""Page Object корзины."""

from playwright.sync_api import Page, Locator
from core.config import settings
from ui.pages.base_page import BasePage


class CartPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def open_cart(self) -> None:
        self.open(settings.cart_url)
        self.page.get_by_role("heading", name="Моя корзина", exact=True).wait_for(state="visible")

    def contains_product(self, product_title: str) -> bool:
        locators = self.page.get_by_text(product_title, exact=False)
        for index in range(locators.count()):
            if locators.nth(index).is_visible():
                return True
        return False

    def is_empty(self) -> bool:
        return self.visible_text("Ваша корзина пуста")

    def open_checkout(self) -> bool:
        candidates = [
            self.page.get_by_role("button", name="Оформить заказ", exact=False),
            self.page.get_by_role("link", name="Оформить заказ", exact=False),
            self.page.get_by_text("Перейти к оформлению", exact=False),
        ]
        for candidate in candidates:
            if candidate.count() > 0 and candidate.first.is_visible():
                candidate.first.click()
                self.page.wait_for_load_state("domcontentloaded")
                return True
        return False
