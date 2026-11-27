"""OOP Showcase tab: runs the live demonstrations of Tasks 2-6."""
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPlainTextEdit, QPushButton, QVBoxLayout, QWidget

from .. import demo


class ShowcaseTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Click a button to run a live demonstration of each OOP concept:"))
        row = QHBoxLayout()
        for label, func in demo.DEMOS:
            button = QPushButton(label)
            button.clicked.connect(lambda _checked=False, f=func: self.output.setPlainText(f()))
            row.addWidget(button)
        layout.addLayout(row)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        mono = QFont("DejaVu Sans Mono", 10)
        mono.setStyleHint(QFont.StyleHint.Monospace)
        self.output.setFont(mono)
        layout.addWidget(self.output)
