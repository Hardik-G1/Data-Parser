
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QPushButton,
    QHBoxLayout,
    QComboBox,
)

class UploadTab(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.create_upload_tab()

    def create_upload_tab(self):
        upload_layout = QVBoxLayout(self)
        upload_layout.setContentsMargins(10, 10, 10, 10)
        upload_layout.setSpacing(10)

        form_layout = QFormLayout()
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(10)

        self.pdf_path_input = QLineEdit()
        self.pdf_path_input.setReadOnly(True)

        browse_button = QPushButton("Browse")
        browse_button.clicked.connect(self.main_window.browse_pdf)

        file_layout = QHBoxLayout()
        file_layout.addWidget(self.pdf_path_input)
        file_layout.addWidget(browse_button)
        
        form_layout.addRow("PDF File:", file_layout)

        self.pdf_type_combo = QComboBox()
        form_layout.addRow("PDF Type:", self.pdf_type_combo)

        parse_button = QPushButton("Parse PDF")
        parse_button.clicked.connect(self.main_window.parse_pdf)

        upload_layout.addLayout(form_layout)
        
        upload_layout.addWidget(parse_button)
        
        upload_layout.addStretch()

    def get_pdf_path(self):
        return self.pdf_path_input.text()

    def set_pdf_path(self, path):
        self.pdf_path_input.setText(path)

    def get_pdf_type(self):
        return self.pdf_type_combo.currentText()

    def clear_pdf_types(self):
        self.pdf_type_combo.clear()

    def add_pdf_type(self, pdf_type):
        self.pdf_type_combo.addItem(pdf_type)
