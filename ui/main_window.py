
import json
from PyQt6 import QtGui
from PyQt6.QtWidgets import (
    QMainWindow,
    QTabWidget,
    QFileDialog,
    QMessageBox,
    QProgressDialog,
)
from PyQt6.QtCore import Qt, QThread

from ui.tabs.config_tab import ConfigTab
from ui.tabs.upload_tab import UploadTab
from ui.tabs.validation_tab import ValidationTab
from workers.pdf_worker import Worker
from utils.config_manager import add_config, get_config, load_configs
from utils.pdf_parser import parse_page_numbers

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Data Parser Visual Alpha")
        self.setGeometry(100, 100, 500, 500)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.parsed_investments = []

        # Create the tabs
        self.config_tab = ConfigTab(self)
        self.upload_tab = UploadTab(self)
        self.validation_tab = ValidationTab(self)

        self.tabs.addTab(self.config_tab, "Config")
        self.tabs.addTab(self.upload_tab, "Upload")
        self.tabs.addTab(self.validation_tab, "Validation")

        self.load_pdf_types()

    def add_config(self, config):
        add_config(config)
        self.load_pdf_types()

    def load_pdf_types(self):
        self.upload_tab.clear_pdf_types()
        configs = load_configs()
        for config in configs:
            self.upload_tab.add_pdf_type(config["pdf_type_name"])

    def browse_pdf(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Open PDF", "", "PDF Files (*.pdf)")
        if file_name:
            self.upload_tab.set_pdf_path(file_name)

    def parse_pdf(self):
        pdf_path = self.upload_tab.get_pdf_path()
        pdf_type = self.upload_tab.get_pdf_type()

        if not pdf_path or not pdf_type:
            return

        config = get_config(pdf_type)

        if not config:
            return

        page_numbers = parse_page_numbers(config["page_numbers"])

        self.progress_dialog = QProgressDialog("Parsing PDF...", "Cancel", 0, len(page_numbers), self)
        self.progress_dialog.setWindowModality(Qt.WindowModality.WindowModal)
        self.progress_dialog.setWindowTitle("Parsing Progress")
        
        self.thread = QThread()
        self.worker = Worker(pdf_path, page_numbers, config)
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(self.parsing_finished)
        self.worker.error.connect(self.parsing_error)
        self.worker.progress.connect(self.update_progress)
        self.progress_dialog.canceled.connect(self.worker.stop)

        self.thread.start()
        self.progress_dialog.show()

    def parsing_finished(self, extracted_data):
        self.progress_dialog.close()
        self.thread.quit()
        self.thread.wait()

        if not extracted_data:
            QMessageBox.warning(self, "No Data", "No data was extracted from the PDF.")
            return

        pdf_type = self.upload_tab.get_pdf_type()
        combined_json = {
            "status": "unaudited",
            "data": extracted_data,
        }

        with open(f"outputs/unaudited/{pdf_type}_unaudited.json", "w") as f:
            json.dump(combined_json, f, indent=4)

        self.validation_tab.display_data_in_table(extracted_data)
        self.tabs.setCurrentIndex(2)

    def parsing_error(self, error_message):
        self.progress_dialog.close()
        self.thread.quit()
        self.thread.wait()
        QMessageBox.critical(self, "Error", error_message)

    def item_changed(self, item):
        row = item.row()
        self.validation_tab.set_row_background_color(row, QtGui.QColor(0, 255, 0, 100))

    def delete_row(self):
        current_row = self.validation_tab.get_current_row()
        if current_row >= 0:
            self.validation_tab.remove_row(current_row)

    def approve_data(self):
        pdf_type = self.upload_tab.get_pdf_type()
        if not pdf_type:
            return

        data = self.validation_tab.get_table_data()

        audited_json = {
            "status": "audited",
            "Fund name": data["Fund name"],
            "Report as-of-date": data["Report as-of-date"],
            "Schedule of Investments": data["Schedule of Investments"],
        }

        with open(f"outputs/audited/{data['Fund name']}_audited.json", "w") as f:
            json.dump(audited_json, f, indent=4)

        self.validation_tab.clear_table()
        QMessageBox.information(self, "Success", "File stored successfully.")

    def load_json(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Open JSON", "", "JSON Files (*.json)")
        if file_name:
            try:
                with open(file_name, "r") as f:
                    data = json.load(f)
                    if "data" in data:
                        self.validation_tab.display_data_in_table(data["data"])
                    else:
                        self.validation_tab.display_data_in_table([data])
            except (FileNotFoundError, json.JSONDecodeError) as e:
                QMessageBox.critical(self, "Error", f"Error loading JSON file: {e}")

    def update_progress(self, i, total):
        self.progress_dialog.setValue(i)
        self.progress_dialog.setLabelText(f"Parsing page {i+1}/{total}")
