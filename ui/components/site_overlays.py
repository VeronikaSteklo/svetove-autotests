"""Обработчики всплывающих элементов сайта Svetove.

На сайте могут появляться:
- подтверждение определённого по IP города;
- рекламное/информационное окно в контейнере #interception.

Обработчики регистрируются на уровне Playwright Page и срабатывают только
когда соответствующий элемент виден и мешает очередному действию/проверке.
"""

from playwright.sync_api import Page, Locator
from core.logger import logger

CITY_CONFIRM_SELECTOR = ".select-city__dropdown__choose__yes"
INTERCEPTION_SHADOW_SELECTOR = "#interception .interception-shadow"


def install_site_overlay_handlers(page: Page) -> None:
    """Регистрирует обработчики для неожиданных оверлеев Svetove.

    Playwright вызывает обработчик перед действием или assertion, если
    указанный оверлей виден. В отличие от force-click, обработчик сначала
    пытается закрыть реальное окно штатным пользовательским действием.
    """
    city_prompt = page.locator(CITY_CONFIRM_SELECTOR)

    def confirm_detected_city() -> None:
        if city_prompt.count() and city_prompt.is_visible():
            city_prompt.click(timeout=3000)
            logger.info("Закрыто всплывающее подтверждение города Svetove")

    page.add_locator_handler(city_prompt, confirm_detected_city)

    interception_shadow = page.locator(INTERCEPTION_SHADOW_SELECTOR)

    def close_interception_popup() -> None:
        close_button = None
        close_selectors = [
            '#interception [aria-label*="закры" i]',
            '#interception [title*="закры" i]',
            '#interception [class*="close" i]',
            "#interception button",
            "#interception a",
            '#interception [role="button"]',
        ]
        close_tokens = ("close", "закры", "крест", "×", "✕", "✖")
        for selector in close_selectors:
            matches = page.locator(selector)
            for index in range(matches.count()):
                candidate = matches.nth(index)
                try:
                    if not candidate.is_visible() or not candidate.is_enabled():
                        continue
                    label = " ".join(
                        str(value or "")
                        for value in (
                            candidate.get_attribute("aria-label"),
                            candidate.get_attribute("title"),
                            candidate.get_attribute("class"),
                            candidate.inner_text(),
                        )
                    ).lower()
                    if any(token in label for token in close_tokens):
                        close_button = candidate
                        break
                except Exception:
                    continue
            if close_button is not None:
                break

        if close_button is not None:
            close_button.click(timeout=3000)
            logger.info("Закрыто всплывающее окно Svetove кнопкой закрытия")
            return

        page.keyboard.press("Escape")
        if not interception_shadow.is_visible():
            logger.info("Закрыто всплывающее окно Svetove клавишей Escape")
            return

        interception_shadow.click(position={"x": 5, "y": 5}, timeout=3000)
        logger.info("Закрыто всплывающее окно Svetove кликом по фону")

    page.add_locator_handler(interception_shadow, close_interception_popup)
