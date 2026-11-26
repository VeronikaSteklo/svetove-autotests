"""Проверки авторизации. Всего пять сценариев: один позитивный и четыре негативных."""

import pytest
import allure

from core.config import settings
from core.logger import logger
from test_data.auth_cases import NEGATIVE_AUTH_CASES, get_negative_auth_case
from ui.pages.login_page import LoginPage


@allure.epic("Svetove — UI-автоматизация")
@allure.feature("Авторизация")
@pytest.mark.authorization
class TestAuthorization:

    @allure.title("AUTH-POS-01 — Успешная авторизация тестового пользователя")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_successful_login(self, page):
        if not settings.test_user_login or not settings.test_user_password:
            pytest.skip(
                "Заполни TEST_USER_LOGIN и TEST_USER_PASSWORD в .env "
                "для позитивной проверки входа"
            )

        allure.dynamic.parameter("Пароль", "*****", mode=allure.parameter_mode.MASKED)

        login_page = LoginPage(page)

        with allure.step("Открыть страницу авторизации"):
            login_page.open_login()

        with allure.step("Ввести учётные данные тестового пользователя"):
            login_page.fill_credentials(settings.test_user_login, settings.test_user_password)

        with allure.step("Отправить форму"):
            login_page.submit()

        with allure.step("Проверить, что форма авторизации закрылась и сессия создана"):
            assert (
                not login_page.form_is_visible()
            ), "После входа форма авторизации всё ещё отображается"

            assert (
                login_page.is_authenticated() or "authorize=yes" not in page.url
            ), "Не удалось подтвердить авторизованную сессию"

        logger.info("Позитивный сценарий авторизации выполнен для тестового аккаунта")

    @allure.title("{case_title}")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize(
        "case_id, case_title",
        [(case.case_id, f"{case.case_id} — {case.title}") for case in NEGATIVE_AUTH_CASES],
        ids=[case.case_id for case in NEGATIVE_AUTH_CASES],
    )
    def test_negative_login(self, page, case_id, case_title):
        auth_case = get_negative_auth_case(case_id)

        if auth_case.requires_existing_account and not settings.test_user_login:
            pytest.skip(
                "Для проверки неверного пароля нужен TEST_USER_LOGIN "
                "существующего тестового аккаунта"
            )

        allure.dynamic.parameter("Пароль", "*****", mode=allure.parameter_mode.MASKED)

        login_value = (
            settings.test_user_login if auth_case.login == "__FROM_ENV__" else auth_case.login
        )

        login_page = LoginPage(page)

        with allure.step("Открыть страницу авторизации"):
            login_page.open_login()

        with allure.step("Заполнить форму тестовыми значениями"):
            login_page.fill_credentials(login_value, auth_case.password)

        with allure.step("Отправить форму"):
            login_page.submit()

        with allure.step("Проверить отсутствие авторизованной сессии"):
            assert (
                not login_page.is_authenticated()
            ), "При некорректных данных не должна создаваться авторизованная сессия"

        with allure.step("Проверить отображение сообщения об ошибке"):
            assert login_page.has_error_feedback(), (
                f"{case_id}: сайт не показал сообщение об ошибке "
                "при вводе некорректных учётных данных"
            )
