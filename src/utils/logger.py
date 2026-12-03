"""Единый модуль логирования событий системы HelpDesk."""
import logging
import re
from config.settings import LOG_FILE_PATH


class SensitiveDataFilter(logging.Filter):
    """Фильтр маскирования паролей, токенов и секретов в сообщениях журнала."""

    PATTERNS = (
        re.compile(r"(password|passwd|pwd|token|secret)\s*[=:]\s*\S+", re.IGNORECASE),
    )

    def filter(self, record: logging.LogRecord) -> bool:
        msg = record.getMessage()
        for pattern in self.PATTERNS:
            msg = pattern.sub(lambda m: f"{m.group(1)}=***MASKED***", msg)
        record.msg = msg
        record.args = ()
        return True


def setup_logger(name: str = "HelpDesk", log_file: str = LOG_FILE_PATH) -> logging.Logger:
    """Настраивает единый иерархический логгер с записью в файл application.log и консоль."""
    root_logger = logging.getLogger("HelpDesk")
    if not root_logger.handlers:
        root_logger.setLevel(logging.DEBUG)
        root_logger.propagate = False
        formatter = logging.Formatter(
            fmt="%(asctime)s %(levelname)s [%(name)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        file_handler.addFilter(SensitiveDataFilter())

        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        console_handler.addFilter(SensitiveDataFilter())

        root_logger.addHandler(file_handler)
        root_logger.addHandler(console_handler)

    return logging.getLogger(name)
