"""Student Learning Portal - entry point.

Usage:
    python main.py              # launch the GUI
    python main.py --init-db    # (re)create the schema first
    python main.py --seed       # also load sample data (implies --init-db)
"""
import sys

from PyQt6.QtWidgets import QApplication, QMessageBox

from slp.controllers import PortalContext
from slp.database import Database
from slp.gui.main_window import MainWindow


def main():
    args = set(sys.argv[1:])
    app = QApplication(sys.argv[:1])
    db = Database()
    try:
        db.connect()
        if "--init-db" in args or "--seed" in args or not db.has_schema():
            db.run_script("schema.sql")
            if "--seed" in args:
                db.run_script("seed.sql")
        context = PortalContext(db)
        context.reload_all()
    except Exception as exc:
        QMessageBox.critical(None, "Database connection failed",
                             f"Could not connect to PostgreSQL:\n{exc}\n\n"
                             "Check the SLP_DB_* environment variables (see README).")
        return 1
    window = MainWindow(context)
    window.show()
    code = app.exec()
    db.close()
    return code


if __name__ == "__main__":
    sys.exit(main())
