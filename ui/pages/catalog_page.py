"""Page Object страницы каталога хрустальных люстр."""

import re
from playwright.sync_api import Page, Locator
from core.config import settings
from ui.pages.base_page import BasePage
from ui.components.header import Header


class CatalogPage(BasePage):
    TITLE = "Хрустальные люстры"
    PRODUCT_TITLE = "Подвесная люстра Freya Charlotte FR1001PL-07W"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.header = Header(page)

    def open_catalog(self) -> None:
        self.open(settings.catalog_url)

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name=self.TITLE, exact=True).first

    @property
    def product_link(self) -> Locator:
        return (
            self.page.locator(f'a[href*="{settings.product_path}"]')
            .filter(has_text=self.PRODUCT_TITLE)
            .first
        )

    @property
    def product_links(self) -> Locator:
        return self.page.locator('a[href*="/catalog/product/"]')

    def filters_are_visible(self) -> bool:
        expected = ["Фильтр", "Розничная цена", "Производитель"]
        for item in expected:
            matches = self.page.get_by_text(re.compile(re.escape(item), re.IGNORECASE))
            if not any(matches.nth(index).is_visible() for index in range(matches.count())):
                return False
        return True

    def open_featured_product(self) -> None:
        if self.product_link.count() == 0:
            raise AssertionError(
                "В каталоге не найдена текстовая ссылка на товар Freya Charlotte FR1001PL-07W "
                f"(ссылка должна содержать {settings.product_path}). Проверь актуальность карточки."
            )
        self.product_link.scroll_into_view_if_needed()
        self.product_link.click()
        self.page.wait_for_load_state("domcontentloaded")
