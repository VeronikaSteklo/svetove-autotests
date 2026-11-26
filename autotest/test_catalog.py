"""Базовые проверки каталога и карточки товара."""
import allure
import pytest
from playwright.sync_api import expect
from ui.pages.catalog_page import CatalogPage
from ui.pages.product_page import ProductPage


@allure.epic("Svetove — UI-автоматизация")
@allure.feature("Каталог и карточка товара")
@pytest.mark.smoke
class TestCatalog:
    @allure.title("CAT-001 — Открытие каталога хрустальных люстр")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_catalog_opens(self, page):
        catalog = CatalogPage(page)
        catalog.open_catalog()
        expect(catalog.heading).to_be_visible()
        expect(catalog.product_links.first).to_be_visible()
        assert catalog.product_links.count() > 0, "В каталоге не отображаются карточки товаров"

    @allure.title("CAT-002 — На странице доступны основные фильтры")
    def test_catalog_filters_are_present(self, page):
        catalog = CatalogPage(page)
        catalog.open_catalog()
        assert catalog.filters_are_visible(), "Не найдены фильтры: Фильтр, Розничная цена, Производитель"

    @allure.title("PROD-001 — Открытие карточки выбранной люстры")
    def test_featured_product_page(self, page):
        catalog = CatalogPage(page)
        catalog.open_catalog()
        catalog.open_featured_product()
        product = ProductPage(page)
        expect(product.heading).to_be_visible()
        expect(page.get_by_text(product.PRODUCT_CODE, exact=True).first).to_be_visible()
        expect(page.get_by_text("В корзину", exact=True).first).to_be_visible()
