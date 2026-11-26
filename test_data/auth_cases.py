"""Базовые негативные наборы авторизации для формы Login + Password."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class AuthCase:
    case_id: str
    title: str
    login: str
    password: str = field(repr=False)
    requires_existing_account: bool = False


NEGATIVE_AUTH_CASES = [
    AuthCase(
        case_id="AUTH-NEG-01",
        title="Пустой логин",
        login="",
        password="Dummy-Password-123!",
    ),
    AuthCase(
        case_id="AUTH-NEG-02",
        title="Пустой пароль",
        login="svetove-automation-nobody@example.invalid",
        password="",
    ),
    AuthCase(
        case_id="AUTH-NEG-03",
        title="Несуществующий аккаунт",
        login="svetove-automation-nobody@example.invalid",
        password="Dummy-Password-123!",
    ),
    AuthCase(
        case_id="AUTH-NEG-04",
        title="Неверный пароль существующего аккаунта",
        login="__FROM_ENV__",
        password="Definitely-Wrong-Password-123!",
        requires_existing_account=True,
    ),
]


def get_negative_auth_case(case_id: str) -> AuthCase:
    """Возвращает негативный сценарий по его ID."""
    for case in NEGATIVE_AUTH_CASES:
        if case.case_id == case_id:
            return case

    raise ValueError(f"Неизвестный сценарий авторизации: {case_id}")
