"""Компонент шапки сайта: глобальный поиск и переход в корзину."""
from playwright.sync_api import Page, Locator
from core.config import settings


class Header:
    def __init__(self, page: Page) -> None:
        self.page = page

    @property
    def search_input(self) -> Locator:
        selectors = [
            'input[placeholder="Поиск"]',
            'input[placeholder*="поиск" i]',
            'input[name="q"]',
            'input[name="search"]',
        ]
        for selector in selectors:
            loc = self.page.locator(selector)
            if loc.count() > 0:
                return loc.first
        raise AssertionError("Не найдено поле поиска в шапке сайта")

    def search(self, query: str) -> None:
        self.search_input.fill(query)
        self.search_input.press("Enter")
        self.page.wait_for_load_state("domcontentloaded")

    def open_cart(self) -> None:
        cart_link = self.page.locator('a[href="/personal/cart/"], a[href*="/personal/cart/"]').first
        if cart_link.count() > 0:
            cart_link.click()
            self.page.wait_for_load_state("domcontentloaded")
            return
        self.page.goto(settings.cart_url, wait_until="domcontentloaded")
