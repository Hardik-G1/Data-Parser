# Data Parser Visual Alpha

This application is a desktop tool designed to extract structured data from PDF documents using a Large Language Model (LLM) and provide a user-friendly interface for validation and auditing.

## 1. Installation

First, install the required Python libraries. Navigate to the project's root directory in your terminal and run:

```bash
pip install -r requirements.txt
```

## 2. Starting the Application

After installing the dependencies, you have to set the API Key, which you have to provide in `config.py`, (not using .env as it is not allowed to be pushed by git) and after that you can start the application. Navigate to the project's root directory in your terminal and run the `main.py` file:

```bash
python main.py
```

The application window will appear, allowing you to configure PDF types, upload PDFs, and validate extracted data.

## 2. System Design

The application is built using PyQt6 for the graphical user interface and leverages Google's Gemini LLM for intelligent data extraction.

### Core Components:

*   **User Interface (UI):** Developed with PyQt6, featuring a `MainWindow` that hosts three main tabs:
    *   **Config Tab:** Allows users to define and manage PDF processing configurations.
    *   **Upload Tab:** Enables users to select PDF files and choose a specific configuration for parsing.
    *   **Validation Tab:** Displays extracted data in a tabular format for review, modification, and approval.
*   **Configuration Management:**
    *   Configurations are defined in the `Config Tab` and stored in `configs/configs.json`.
    *   `utils/config_manager.py` handles loading, saving, and retrieving these configurations.
    *   `config.py` stores the API key (Note: Direct saving of API keys is a security risk and should be replaced with environment variables or secure configuration management).
*   **PDF Processing Worker:**
    *   `workers/pdf_worker.py` contains the core logic for PDF parsing. It runs in a separate `QThread` to keep the UI responsive.
    *   It uses `PyPDF2` to extract text from specified PDF pages.
    *   `utils/pdf_parser.py` assists in converting user-friendly page ranges into 0-indexed page numbers.
*   **LLM Integration:**
    *   The extracted text from PDFs is sent to the Google Gemini LLM (`gemini-2.5-flash`) via `pdf_worker.Worker.call_llm()`.
    *   A detailed `system_instruction` guides the LLM to extract specific data points and return them in a structured JSON format, including a "confidence" score for each extracted item.
*   **Data Flow:**
    1.  User defines/selects a PDF configuration in the `Config Tab`.
    2.  User selects a PDF and the corresponding configuration in the `Upload Tab`, then initiates parsing.
    3.  The `pdf_worker` extracts text from the PDF and sends it to the LLM.
    4.  The LLM returns structured JSON data.
    5.  The application saves this initial output as an "unaudited" JSON file in `outputs/unaudited/`.
    6.  The data is displayed in the `Validation Tab` for user review.
    7.  After user validation and modifications, the data can be "approved," saving it as an "audited" JSON file in `outputs/audited/`.

