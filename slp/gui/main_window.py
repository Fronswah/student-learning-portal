"""Main window: tabs, status bar, menu and accessible styling."""
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QMainWindow, QMessageBox, QTabWidget

from .crud_tab import CrudTab
from .dashboard import DashboardTab
from .showcase import ShowcaseTab

STYLE = """
QWidget { font-size: 13px; }
QMainWindow, QWidget { background: #f5f7fa; color: #1f2933; }
QGroupBox { font-weight: bold; border: 1px solid #cbd2d9; border-radius: 6px; margin-top: 10px; padding: 10px; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; }
QLineEdit, QSpinBox, QComboBox, QDateEdit, QPlainTextEdit { background: white; border: 1px solid #9aa5b1; border-radius: 4px; padding: 4px; }
QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QDateEdit:focus, QPlainTextEdit:focus { border: 2px solid #1f6feb; }
QPushButton { background: #e4e7eb; border: 1px solid #9aa5b1; border-radius: 4px; padding: 6px 12px; }
QPushButton:hover { background: #d3d8de; }
QPushButton:disabled { color: #9aa5b1; }
QPushButton#primary { background: #1f6feb; color: white; border: none; font-weight: bold; }
QPushButton#danger { background: #c62828; color: white; border: none; }
QPushButton#danger:disabled { background: #e4b5b5; }
QTableWidget { background: white; alternate-background-color: #eef2f7; gridline-color: #d3d8de; selection-background-color: #1f6feb; selection-color: white; }
QHeaderView::section { background: #243b53; color: white; padding: 5px; border: none; font-weight: bold; }
QLabel#heading { font-size: 20px; font-weight: bold; color: #243b53; }
QLabel#hint { color: #52606d; font-size: 11px; }
QFrame#card { background: white; border: 1px solid #cbd2d9; border-radius: 8px; }
QFrame#card QLabel { background: transparent; border: none; }
QLabel#cardNumber { font-size: 28px; font-weight: bold; color: #1f6feb; }
QTabBar::tab { padding: 8px 14px; background: #e4e7eb; border: 1px solid #cbd2d9; border-bottom: none; }
QTabBar::tab:selected { background: white; font-weight: bold; }
"""


class MainWindow(QMainWindow):
    def __init__(self, context):
        super().__init__()
        self.ctx = context
        self.setWindowTitle("Student Learning Portal - PROG211 Group Project")
        self.resize(1180, 680)
        self.setStyleSheet(STYLE)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self.statusBar().showMessage("Connected to PostgreSQL. Ready.")

        self.dashboard = DashboardTab(context)
        self.tabs.addTab(self.dashboard, "Dashboard")
        self.crud_tabs = []
        for controller in context.all_controllers:
            tab = CrudTab(controller, self.statusBar().showMessage)
            self.crud_tabs.append(tab)
            self.tabs.addTab(tab, controller.title)
        self.tabs.addTab(ShowcaseTab(), "OOP Showcase")
        self.tabs.currentChanged.connect(lambda _i: self.refresh_all_tabs())

        about = QAction("About / DPG", self)
        about.triggered.connect(self.show_about)
        self.menuBar().addAction(about)

    def refresh_all_tabs(self):
        self.dashboard.refresh()
        for tab in self.crud_tabs:
            tab.refresh()

    def show_about(self):
        QMessageBox.information(
            self, "About",
            "Student Learning Portal v1.0\n\nOpen source (MIT) - aligned with SDG 4: Quality Education "
            "and the Digital Public Goods Standard. Built with Python, PyQt6 and PostgreSQL.")
