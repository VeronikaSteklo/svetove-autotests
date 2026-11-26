"""Фабрика браузера Playwright."""
from playwright.sync_api import Browser, Playwright
from core.config import settings
from core.logger import logger


def launch_browser(playwright: Playwright) -> Browser:
    browser_type = getattr(playwright, settings.browser, None)
    if browser_type is None:
        raise ValueError(
            f"Неизвестный браузер: {settings.browser}. Допустимые значения: chromium, firefox, webkit."
        )
    logger.info("Запуск браузера: {} (headless={})", settings.browser, settings.headless)
    return browser_type.launch(headless=settings.headless)
