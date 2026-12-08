"""Единая точка входа в приложение HelpDesk Support System с глобальной обработкой ошибок."""
import sys
from src.exceptions import HelpDeskError
from src.services.application import HelpDeskApplication
from src.utils.logger import setup_logger

logger = setup_logger("HelpDesk.Main")


def handle_global_exception(exc_type, exc_value, exc_traceback) -> None:
    """Глобальный перехватчик необработанных исключений приложения."""
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    logger.critical(
        f"Необработанное глобальное исключение ({exc_type.__name__}): {exc_value}",
        exc_info=(exc_type, exc_value, exc_traceback),
    )
    print("[Критическая ошибка] Работа приложения прервана. Сведения записаны в журнал.")


sys.excepthook = handle_global_exception


def main() -> int:
    """Инициализирует и запускает приложение HelpDesk."""
    try:
        app = HelpDeskApplication()
        app.run_integrated_workflow()
        return 0
    except HelpDeskError as exc:
        logger.error(f"Ошибка предметной области [{exc.code}]: {exc}")
        print(f"[Ошибка] {exc.user_message}")
        return 1
    except Exception as exc:
        logger.critical(f"Критическая ошибка выполнения приложения: {exc}", exc_info=True)
        print("[Критическая ошибка] Произошёл непредвиденный сбой. Обратитесь к администратору.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
