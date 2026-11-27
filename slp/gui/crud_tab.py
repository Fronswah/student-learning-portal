"""Task 1: one reusable CRUD tab (form + table + buttons) driven by a controller."""
from datetime import date

from PyQt6.QtCore import QDate, Qt
from PyQt6.QtWidgets import (QAbstractItemView, QComboBox, QDateEdit, QFormLayout, QGroupBox,
                             QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMessageBox,
                             QPlainTextEdit, QPushButton, QSpinBox, QTableWidget,
                             QTableWidgetItem, QVBoxLayout, QWidget)

from ..controllers import EntityController, PortalError


class CrudTab(QWidget):
    def __init__(self, controller: EntityController, status_callback=None):
        super().__init__()
        self.controller = controller
        self.status = status_callback or (lambda text: None)
        self.selected_id = None
        self.widgets = {}
        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------- layout
    def _build_ui(self):
        root = QHBoxLayout(self)

        form_box = QGroupBox(f"{self.controller.title} - details")
        form_box.setMinimumWidth(340)
        form_box.setMaximumWidth(420)
        self.form = QFormLayout(form_box)
        self.form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        for spec in self.controller.fields:
            widget = self._make_widget(spec)
            self.widgets[spec.key] = widget
            label = spec.label + (" *" if spec.required else "")
            self.form.addRow(label, widget)

        self.add_btn = QPushButton("Add")
        self.update_btn = QPushButton("Update")
        self.delete_btn = QPushButton("Delete")
        self.clear_btn = QPushButton("Clear")
        self.add_btn.setToolTip("Save the form as a NEW record in PostgreSQL (Ctrl+N)")
        self.update_btn.setToolTip("Save changes to the selected record")
        self.delete_btn.setToolTip("Delete the selected record")
        self.clear_btn.setToolTip("Empty the form and deselect")
        self.add_btn.setShortcut("Ctrl+N")
        self.delete_btn.setObjectName("danger")
        self.add_btn.setObjectName("primary")
        self.add_btn.clicked.connect(self.on_add)
        self.update_btn.clicked.connect(self.on_update)
        self.delete_btn.clicked.connect(self.on_delete)
        self.clear_btn.clicked.connect(self.clear_form)
        buttons = QHBoxLayout()
        for b in (self.add_btn, self.update_btn, self.delete_btn, self.clear_btn):
            buttons.addWidget(b)
        self.form.addRow(buttons)
        note = QLabel("* required field")
        note.setObjectName("hint")
        self.form.addRow(note)

        right = QVBoxLayout()
        search_row = QHBoxLayout()
        search_row.addWidget(QLabel("Search:"))
        self.search = QLineEdit()
        self.search.setPlaceholderText("Type to filter the table...")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.refresh_table)
        search_row.addWidget(self.search)
        self.count_label = QLabel("")
        search_row.addWidget(self.count_label)
        right.addLayout(search_row)

        self.table = QTableWidget(0, len(self.controller.columns))
        self.table.setHorizontalHeaderLabels(self.controller.columns)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.itemSelectionChanged.connect(self.on_select)
        right.addWidget(self.table)

        root.addWidget(form_box)
        root.addLayout(right, 1)
        self._update_buttons()

    def _make_widget(self, spec):
        if spec.kind == "int":
            w = QSpinBox()
            w.setRange(spec.minimum, spec.maximum)
        elif spec.kind == "date":
            w = QDateEdit(QDate.currentDate())
            w.setCalendarPopup(True)
            w.setDisplayFormat("yyyy-MM-dd")
        elif spec.kind == "combo":
            w = QComboBox()
        elif spec.kind == "multiline":
            w = QPlainTextEdit()
            w.setFixedHeight(80)
        else:
            w = QLineEdit()
            if spec.kind == "float":
                w.setPlaceholderText("leave blank if not graded")
        w.setAccessibleName(spec.label)
        return w

    # --------------------------------------------------------- data <-> form
    def _fill_choices(self):
        for spec in self.controller.fields:
            if spec.kind != "combo":
                continue
            combo = self.widgets[spec.key]
            previous = combo.currentData()
            combo.clear()
            pairs = spec.choices() if spec.choices else spec.static_choices
            for value, text in pairs:
                combo.addItem(text, value)
            index = combo.findData(previous)
            combo.setCurrentIndex(index if index >= 0 else 0)

    def read_form(self):
        data = {}
        for spec in self.controller.fields:
            w = self.widgets[spec.key]
            if spec.kind == "int":
                data[spec.key] = w.value()
            elif spec.kind == "date":
                data[spec.key] = w.date().toPyDate()
            elif spec.kind == "combo":
                if w.currentData() is None:
                    raise ValueError(f"Please choose a value for '{spec.label}'. "
                                     "Add the related record first if the list is empty.")
                data[spec.key] = w.currentData()
            elif spec.kind == "multiline":
                data[spec.key] = w.toPlainText()
            elif spec.kind == "float":
                text = w.text().strip()
                try:
                    data[spec.key] = float(text) if text else None
                except ValueError:
                    raise ValueError(f"'{spec.label}' must be a number.") from None
            else:
                data[spec.key] = w.text()
        return data

    def write_form(self, values):
        for spec in self.controller.fields:
            w = self.widgets[spec.key]
            value = values.get(spec.key)
            if spec.kind == "int":
                w.setValue(int(value))
            elif spec.kind == "date":
                w.setDate(QDate(value.year, value.month, value.day))
            elif spec.kind == "combo":
                w.setCurrentIndex(max(0, w.findData(value)))
            elif spec.kind == "multiline":
                w.setPlainText(value or "")
            elif spec.kind == "float":
                w.setText("" if value is None else f"{value:g}")
            else:
                w.setText(value or "")

    def clear_form(self):
        self.selected_id = None
        self.table.clearSelection()
        for spec in self.controller.fields:
            w = self.widgets[spec.key]
            if spec.kind == "int":
                w.setValue(spec.minimum)
            elif spec.kind == "date":
                w.setDate(QDate.currentDate())
            elif spec.kind == "combo":
                w.setCurrentIndex(0 if w.count() else -1)
            elif spec.kind == "multiline":
                w.clear()
            else:
                w.clear()
        self._update_buttons()

    # ------------------------------------------------------------- table
    def refresh(self):
        self._fill_choices()
        self.refresh_table()

    def refresh_table(self):
        rows = self.controller.rows(self.search.text().strip())
        self.table.setRowCount(len(rows))
        for r, (entity_id, cells) in enumerate(rows):
            for c, text in enumerate(cells):
                item = QTableWidgetItem(text)
                if c == 0:
                    item.setData(Qt.ItemDataRole.UserRole, entity_id)
                self.table.setItem(r, c, item)
        self.count_label.setText(f"{len(rows)} record(s)")
        self._update_buttons()

    def on_select(self):
        rows = self.table.selectionModel().selectedRows()
        if not rows:
            self.selected_id = None
        else:
            self.selected_id = self.table.item(rows[0].row(), 0).data(Qt.ItemDataRole.UserRole)
            obj = self.controller.registry.get(self.selected_id)
            if obj is not None:
                self.write_form(self.controller.form_values(obj))
        self._update_buttons()

    def _update_buttons(self):
        has = self.selected_id is not None
        self.update_btn.setEnabled(has)
        self.delete_btn.setEnabled(has)

    # ------------------------------------------------------------ actions
    def _run(self, action, success_text):
        try:
            action()
        except (ValueError, PortalError) as exc:
            QMessageBox.warning(self, "Cannot save", str(exc))
            self.status(f"Error: {exc}")
            return False
        except Exception as exc:                       # unexpected: do not crash the GUI
            QMessageBox.critical(self, "Unexpected error", str(exc))
            self.status(f"Error: {exc}")
            return False
        self.status(success_text)
        return True

    def on_add(self):
        def action():
            self.controller.create(self.read_form())
        if self._run(action, f"{self.controller.title}: record added."):
            self.clear_form()
            self.refresh_table()
            self.window().refresh_all_tabs()

    def on_update(self):
        def action():
            self.controller.update(self.selected_id, self.read_form())
        if self._run(action, f"{self.controller.title}: record updated."):
            self.refresh_table()
            self.window().refresh_all_tabs()

    def on_delete(self):
        if self.selected_id is None:
            return
        answer = QMessageBox.question(self, "Confirm delete",
                                      "Delete the selected record? Related records may also be removed.")
        if answer != QMessageBox.StandardButton.Yes:
            return
        if self._run(lambda: self.controller.delete(self.selected_id),
                     f"{self.controller.title}: record deleted."):
            self.clear_form()
            self.window().refresh_all_tabs()
