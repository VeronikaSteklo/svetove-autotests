"""Fixtures pytest, браузерная сессия и скриншоты при падении."""

from pathlib import Path
import pytest
import allure
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from core.browser import launch_browser
from core.config import ROOT_DIR, settings
from core.logger import logger, configure_logger
from ui.components.site_overlays import install_site_overlay_handlers


@pytest.fixture(scope="session")
def browser() -> Browser:
    configure_logger()
    with sync_playwright() as playwright:
        browser_instance = launch_browser(playwright)
        yield browser_instance
        browser_instance.close()


@pytest.fixture()
def context(browser: Browser) -> BrowserContext:
    context_instance = browser.new_context(
        viewport={"width": 1440, "height": 1000},
        locale="ru-RU",
        timezone_id="Europe/Warsaw",
        ignore_https_errors=False,
    )
    yield context_instance
    context_instance.close()


@pytest.fixture()
def page(context: BrowserContext) -> Page:
    page_instance = context.new_page()
    page_instance.set_default_timeout(settings.timeout_ms)
    page_instance.set_default_navigation_timeout(settings.navigation_timeout_ms)
    install_site_overlay_handlers(page_instance)
    yield page_instance
    page_instance.close()


@pytest.fixture(autouse=True)
def log_test_name(request: pytest.FixtureRequest):
    logger.info("Старт теста: {}", request.node.nodeid)
    yield
    logger.info("Завершение теста: {}", request.node.nodeid)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return

    page_instance = item.funcargs.get("page")
    if page_instance is None:
        return

    screenshot_dir = ROOT_DIR / "screenshots"
    screenshot_dir.mkdir(parents=True, exist_ok=True)
    safe_name = item.nodeid.replace("/", "_").replace("::", "_").replace("[", "_").replace("]", "")
    screenshot_path = screenshot_dir / f"{safe_name}.png"
    try:
        page_instance.screenshot(path=str(screenshot_path), full_page=True)
        allure.attach.file(
            str(screenshot_path),
            name="Скриншот при падении",
            attachment_type=allure.attachment_type.PNG,
        )
        logger.error("Тест упал. Скриншот сохранён: {}", screenshot_path)
    except Exception as exc:
        logger.error("Не удалось сохранить скриншот: {}", type(exc).__name__)
