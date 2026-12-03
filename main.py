"""Единая точка входа в приложение HelpDesk Support System (main.py)."""
import sys
from src.services.application import HelpDeskApplication
from src.utils.logger import setup_logger

logger = setup_logger("HelpDesk.Main")


def main() -> int:
    """Инициализирует и запускает приложение HelpDesk."""
    try:
        app = HelpDeskApplication()
        app.run_integrated_workflow()
        return 0
    except Exception as exc:
        logger.critical(f"Критическая ошибка выполнения приложения: {exc}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
