"""Page Object страницы авторизации Svetove."""
from playwright.sync_api import Page, Locator
from core.config import settings
from core.logger import logger
from ui.pages.base_page import BasePage


class LoginPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def open_login(self) -> None:
        self.open(settings.auth_url)
        self.page.get_by_role("heading", name="Авторизация", exact=True).wait_for(state="visible")

    @property
    def login_input(self) -> Locator:
        selectors = [
            'input[name="login"]',
            'input#login',
            'input[placeholder="login"]',
            'input[placeholder*="Логин" i]',
        ]
        for selector in selectors:
            locator = self.page.locator(selector)
            if locator.count() > 0:
                return locator.first
        return self.page.get_by_label("Логин", exact=False).first

    @property
    def password_input(self) -> Locator:
        selectors = [
            'input[name="password"]',
            'input#password',
            'input[placeholder="password"]',
            'input[type="password"]',
        ]
        for selector in selectors:
            locator = self.page.locator(selector)
            if locator.count() > 0:
                return locator.first
        raise AssertionError("Не найдено поле пароля на странице авторизации")

    @property
    def login_form(self) -> Locator:
        return self.page.locator("form").filter(has=self.login_input).first

    def form_is_visible(self) -> bool:
        return self.login_input.is_visible() and self.password_input.is_visible()

    def fill_credentials(self, login: str, password: str) -> None:
        # В лог не попадают значения полей авторизации.
        self.login_input.fill(login)
        self.password_input.fill(password)

    def submit(self) -> None:
        form = self.login_form
        selectors = ['button[type="submit"]', 'input[type="submit"]', 'button']
        for selector in selectors:
            button = form.locator(selector)
            if button.count() > 0:
                button.first.click()
                self.page.wait_for_load_state("domcontentloaded")
                return
        logger.debug("Кнопка отправки не найдена; отправляем форму клавишей Enter")
        self.password_input.press("Enter")
        self.page.wait_for_load_state("domcontentloaded")

    def is_authenticated(self) -> bool:
        body = self.body_text().lower()
        logout_markers = ("выйти", "выход из аккаунта", "личный кабинет: выход")
        return any(marker in body for marker in logout_markers) and not self.form_is_visible()

    def has_error_feedback(self) -> bool:
        body = self.body_text().lower()
        markers = ("ошибка", "невер", "не существует", "заполн", "обязательное поле", "неправиль")
        return any(marker in body for marker in markers)

    def was_login_rejected(self) -> bool:
        """Проверяет отказ во входе без требования текстового сообщения.

        На Svetove неуспешная попытка может завершаться простым возвратом
        к той же форме без заметного сообщения об ошибке. Поэтому главным
        признаком отказа является оставшаяся открытой форма авторизации;
        текст ошибки учитывается, если сайт всё-таки его показывает.
        """
        return self.form_is_visible() or self.has_error_feedback()
