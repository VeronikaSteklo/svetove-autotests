"""Базовая обёртка над Playwright Locator."""
from playwright.sync_api import Locator


class BaseElement:
    def __init__(self, locator: Locator, name: str = "element") -> None:
        self.locator = locator
        self.name = name

    def click(self, *, timeout: int | None = None) -> None:
        self.locator.click(timeout=timeout)

    def fill(self, value: str, *, timeout: int | None = None) -> None:
        self.locator.fill(value, timeout=timeout)

    def text(self) -> str:
        return self.locator.inner_text().strip()

    def is_visible(self) -> bool:
        return self.locator.is_visible()

    def count(self) -> int:
        return self.locator.count()
