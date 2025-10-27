
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QPushButton,
)

class ConfigTab(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.create_config_tab()

    def create_config_tab(self):
        config_layout = QVBoxLayout(self)
        config_layout.setContentsMargins(10, 10, 10, 10)
        config_layout.setSpacing(5)  

        config_form = QFormLayout()
        config_form.setContentsMargins(0, 0, 0, 0)
        config_form.setSpacing(5)
        config_layout.addLayout(config_form)

        self.page_numbers_input = QLineEdit()
        
        self.two_section_page_combo = QComboBox()
        self.two_section_page_combo.addItems(["False", "True"])

        self.skip_line_input = QLineEdit()
        self.key_mapping_input = QLineEdit()
        self.data_points_input = QLineEdit()
        self.pdf_type_name_input = QLineEdit()
        add_config_button = QPushButton("Add Config")
        add_config_button.clicked.connect(self.add_config)

        config_form.addRow("Page Numbers (e.g., 1-4, 7, 8):", self.page_numbers_input)
        config_form.addRow("Two Section Page:", self.two_section_page_combo)
        config_form.addRow("Skip Line if Starts With:", self.skip_line_input)
        config_form.addRow("Key Mapping (e.g., country:region):", self.key_mapping_input)
        config_form.addRow("Data Points (comma-separated):", self.data_points_input)
        config_form.addRow("PDF Type Name:", self.pdf_type_name_input)
        config_layout.addWidget(add_config_button)

    def add_config(self):
        config = {
            "pdf_type_name": self.pdf_type_name_input.text(),
            "page_numbers": self.page_numbers_input.text(),
            "two_section_page": self.two_section_page_combo.currentText() == "True",
            "skip_line_if_starts_with": self.skip_line_input.text(),
            "key_mapping": self.key_mapping_input.text(),
            "data_points": self.data_points_input.text(),
        }
        self.main_window.add_config(config)
        self.pdf_type_name_input.clear()
        self.page_numbers_input.clear()
        self.two_section_page_combo.setCurrentIndex(0)
        self.skip_line_input.clear()
        self.key_mapping_input.clear()
        self.data_points_input.clear()
