"""Единая точка входа в приложение HelpDesk Support System (main.py)."""
import sys
from src.services.application import HelpDeskApplication


def main() -> int:
    """Инициализирует и запускает интегрированное приложение HelpDesk."""
    try:
        app = HelpDeskApplication()
        app.run_integrated_workflow()
        return 0
    except Exception as exc:
        print(f"[КРИТИЧЕСКАЯ ОШИБКА ЗАПУСКА]: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
