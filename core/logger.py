"""Настройка логирования. Пароли и персональные данные в лог не передаются."""
from loguru import logger
from core.config import ROOT_DIR, settings


def configure_logger() -> None:
    log_dir = ROOT_DIR / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    logger.remove()
    level = settings.log_level if settings.log_level in {"DEBUG", "INFO", "WARNING", "ERROR"} else "INFO"
    logger.add(
        str(log_dir / "autotests.log"),
        level=level,
        rotation="5 MB",
        retention="7 days",
        encoding="utf-8",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level:<8} | {message}",
    )
    logger.add(
        lambda message: print(message, end=""),
        level=level,
        format="<green>{time:HH:mm:ss}</green> | <level>{level:<8}</level> | {message}",
        colorize=True,
    )


__all__ = ["logger", "configure_logger"]
