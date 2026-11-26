"""Общие действия для всех Page Object."""
from playwright.sync_api import Page, Locator
from core.config import settings
from core.logger import logger


class BasePage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.page.set_default_timeout(settings.timeout_ms)
        self.page.set_default_navigation_timeout(settings.navigation_timeout_ms)

    def open(self, url: str) -> None:
        logger.info("Открытие страницы: {}", url)
        self.page.goto(url, wait_until="domcontentloaded")

    def body_text(self) -> str:
        return self.page.locator("body").inner_text()

    def visible_text(self, text: str) -> bool:
        locator = self.page.get_by_text(text, exact=False).first
        return locator.count() > 0 and locator.is_visible()

    def first_visible(self, selectors: list[str]) -> Locator:
        for selector in selectors:
            locator = self.page.locator(selector)
            if locator.count() > 0:
                return locator.first
        raise AssertionError(f"Не найден элемент по селекторам: {selectors}")
