"""Page Object карточки товара."""
from playwright.sync_api import Page, Locator
from core.config import settings
from ui.pages.base_page import BasePage


class ProductPage(BasePage):
    PRODUCT_TITLE = "Подвесная люстра Freya Charlotte FR1001PL-07W"
    PRODUCT_CODE = "163674"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def open_product(self) -> None:
        self.open(settings.product_url)

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name=self.PRODUCT_TITLE, exact=True).first

    @property
    def add_to_cart_button(self) -> Locator:
        candidates = self.page.get_by_text("В корзину", exact=True)
        return candidates.first

    def add_to_cart(self) -> None:
        if self.add_to_cart_button.count() == 0:
            raise AssertionError("На карточке товара не найдена кнопка «В корзину»")
        self.add_to_cart_button.click()
