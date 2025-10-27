
from PyQt6 import QtGui
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
    QHBoxLayout,
)
from PyQt6.QtCore import Qt

class ValidationTab(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.create_validation_tab()

    def create_validation_tab(self):
        validation_layout = QVBoxLayout(self)

        self.table = QTableWidget()
        self.table.setEditTriggers(QTableWidget.EditTrigger.DoubleClicked | QTableWidget.EditTrigger.EditKeyPressed)
        self.table.itemChanged.connect(self.main_window.item_changed)
        validation_layout.addWidget(self.table)

        approve_button = QPushButton("Approve")
        approve_button.clicked.connect(self.main_window.approve_data)

        delete_button = QPushButton("Delete")
        delete_button.clicked.connect(self.main_window.delete_row)

        load_json_button = QPushButton("Load JSON")
        load_json_button.clicked.connect(self.main_window.load_json)

        button_layout = QHBoxLayout()
        button_layout.addWidget(approve_button)
        button_layout.addWidget(delete_button)
        button_layout.addWidget(load_json_button)

        validation_layout.addLayout(button_layout)

    def display_data_in_table(self, data):
        self.table.itemChanged.disconnect(self.main_window.item_changed)
        self.table.setRowCount(0)
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels(["Fund name", "Report as-of-date", "Security name", "Security type", "Country", "Sector", "Number of shares", "Principle", "Market value", "Confidence"])
        for item in data:
            start_row = self.table.rowCount()
            for i, investment in enumerate(item["Schedule of Investments"]):
                row_position = self.table.rowCount()
                self.table.insertRow(row_position)
                if i == 0:
                    self.table.setItem(row_position, 0, QTableWidgetItem(item["Fund name"]))
                    self.table.setItem(row_position, 1, QTableWidgetItem(item["Report as-of-date"]))
                self.table.setItem(row_position, 2, QTableWidgetItem(investment["Security name"]))
                self.table.setItem(row_position, 3, QTableWidgetItem(investment["Security type"]))
                self.table.setItem(row_position, 4, QTableWidgetItem(investment["Country"]))
                self.table.setItem(row_position, 5, QTableWidgetItem(investment["Sector"]))
                self.table.setItem(row_position, 6, QTableWidgetItem(str(investment["Number of shares"])))
                self.table.setItem(row_position, 7, QTableWidgetItem(str(investment["Principle"])))
                self.table.setItem(row_position, 8, QTableWidgetItem(str(investment["Market value"])))
                confidence_item = QTableWidgetItem(str(investment["confidence"]))
                confidence_item.setFlags(confidence_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(row_position, 9, confidence_item)
                if float(investment["confidence"]) < 0.8:
                    for j in range(10):
                        self.table.item(row_position, j).setBackground(QtGui.QColor(255, 0, 0, 100))
            if len(item["Schedule of Investments"]) > 1:
                self.table.setSpan(start_row, 0, len(item["Schedule of Investments"]), 1)
                self.table.setSpan(start_row, 1, len(item["Schedule of Investments"]), 1)
        self.table.itemChanged.connect(self.main_window.item_changed)

    def get_table_data(self):
        investments = []
        for row in range(self.table.rowCount()):
            investments.append(
                {
                    "Security name": self.table.item(row, 2).text(),
                    "Security type": self.table.item(row, 3).text(),
                    "Country": self.table.item(row, 4).text(),
                    "Sector": self.table.item(row, 5).text(),
                    "Number of shares": self.table.item(row, 6).text(),
                    "Principle": self.table.item(row, 7).text(),
                    "Market value": self.table.item(row, 8).text(),
                    "confidence": self.table.item(row, 9).text(),
                }
            )
        return {
            "Fund name": self.table.item(0, 0).text(),
            "Report as-of-date": self.table.item(0, 1).text(),
            "Schedule of Investments": investments,
        }

    def get_current_row(self):
        return self.table.currentRow()

    def remove_row(self, row):
        self.table.removeRow(row)

    def set_row_background_color(self, row, color):
        for j in range(self.table.columnCount()):
            if self.table.item(row, j) is not None:
                self.table.item(row, j).setBackground(color)

    def clear_table(self):
        self.table.setRowCount(0)
