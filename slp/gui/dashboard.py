"""Dashboard tab: totals + per-course summary (PostgreSQL VIEW)."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QAbstractItemView, QFrame, QGridLayout, QHBoxLayout, QHeaderView,
                             QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)


class DashboardTab(QWidget):
    def __init__(self, context):
        super().__init__()
        self.ctx = context
        layout = QVBoxLayout(self)
        heading = QLabel("Student Learning Portal - Overview")
        heading.setObjectName("heading")
        layout.addWidget(heading)

        self.cards_layout = QHBoxLayout()
        layout.addLayout(self.cards_layout)

        layout.addWidget(QLabel("Course summary (live from PostgreSQL view v_course_summary):"))
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Code", "Title", "Instructor", "Students", "Average grade"])
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        self.refresh()

    def _card(self, title, value):
        frame = QFrame()
        frame.setObjectName("card")
        box = QVBoxLayout(frame)
        number = QLabel(str(value))
        number.setObjectName("cardNumber")
        number.setAlignment(Qt.AlignmentFlag.AlignCenter)
        caption = QLabel(title)
        caption.setAlignment(Qt.AlignmentFlag.AlignCenter)
        box.addWidget(number)
        box.addWidget(caption)
        return frame

    def refresh(self):
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for title, count in self.ctx.totals().items():
            self.cards_layout.addWidget(self._card(title, count))
        rows = self.ctx.course_summary()
        self.table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            avg = "-" if row["average_grade"] is None else f"{float(row['average_grade']):.1f}"
            for c, text in enumerate([row["code"], row["title"], row["instructor"],
                                      row["students_enrolled"], avg]):
                self.table.setItem(r, c, QTableWidgetItem(str(text)))
