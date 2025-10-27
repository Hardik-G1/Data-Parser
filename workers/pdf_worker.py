import re
import json
import PyPDF2
from google import genai
from google.genai import types
from google.genai import types
from PyQt6.QtCore import QObject, pyqtSignal
response_schema = types.Schema(
    type=types.Type.OBJECT,
    properties={
        "Fund name": types.Schema(
            type=types.Type.STRING,
            description="The full name of the mutual fund."
        ),
        "Report as-of-date": types.Schema(
            type=types.Type.STRING,
            description="The 'as-of' date of the report."
        ),
        "Schedule of Investments": types.Schema(
            type=types.Type.ARRAY,
            description="A list of all investment holdings from the 'Schedule of Investments' table.",
            items=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "Security name": types.Schema(
                        type=types.Type.STRING,
                        description="The name of the security or holding."
                    ),
                    "Security type": types.Schema(
                        type=types.Type.STRING,
                        description="The type of the security (e.g., Common Stock, Convertible Bond)."
                    ),
                    "Country": types.Schema(
                        type=types.Type.STRING,
                        description="The country of the security, preferably in ISO3 format. Use null if not available."
                    ),
                    "Sector": types.Schema(
                        type=types.Type.STRING,
                        description="The industry sector of the security. Use null if not available."
                    ),
                    "Number of shares": types.Schema(
                        type=types.Type.NUMBER,
                        description="The number of shares held. Use null if not applicable or not found."
                    ),
                    "Principle": types.Schema(
                        type=types.Type.NUMBER,
                        description="The principal amount, often used for bonds. Use null if not applicable or not found."
                    ),
                    "Market value": types.Schema(
                        type=types.Type.NUMBER,
                        description="The market value of the holding. Use null if not found."
                    ),
                    "confidence": types.Schema(
                        type=types.Type.NUMBER,
                        description="The Confidence of the data presented from 0.0 to 1.0."
                    ),
                },
                required=[
                    "Security name", "Security type", "Country", "Sector",
                    "Number of shares", "Principle", "Market value","confidence"
                ]
            )
        ),
    },
    required=["Fund name", "Report as-of-date", "Schedule of Investments" ]
)
class Worker(QObject):
    finished = pyqtSignal(list)
    error = pyqtSignal(str)
    progress = pyqtSignal(int, int)

    def __init__(self, pdf_path, page_numbers, config):
        super().__init__()
        self.pdf_path = pdf_path
        self.page_numbers = page_numbers
        self.config = config
        self.running = True

    def run(self):
        extracted_data = []
        try:
            with open(self.pdf_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for i, page_num in enumerate(self.page_numbers):
                    if not self.running:
                        break

                    self.progress.emit(i, len(self.page_numbers))

                    if page_num < len(reader.pages):
                        page = reader.pages[page_num]
                        text = page.extract_text()
                        
                        try:
                            llm_response = self.call_llm(text)
                            if llm_response:
                                extracted_data.append(llm_response)
                        except Exception as e:
                            self.error.emit(f"Error calling LLM: {e}")
                            return

            if self.running:
                self.finished.emit(extracted_data)

        except Exception as e:
            self.error.emit(str(e))

    def stop(self):
        self.running = False

    def call_llm(self, text):
        from config import API_KEY
        client = genai.Client(api_key=API_KEY)

        response = client.models.generate_content(model="gemini-2.5-flash", config=types.GenerateContentConfig(thinking_config=types.ThinkingConfig(thinking_budget=0),response_mime_type="application/json",response_schema=response_schema,system_instruction="Extract the data points from the following text and return it as a JSON object with a confidence rating for each data point. The data points are: Fund name, Report as-of-date, Security name, Security type, Country, Sector, Number of shares, Principle, Market value. The JSON object should have the following format: {{'Fund name': '...', 'Report as-of-date': '...', 'Schedule of Investments': [{{'Security name': '...', 'Security type': '...', 'Country': '...', 'Sector': '...', 'Number of shares': '...', 'Principle': '...', 'Market value': '...', 'confidence': '...'}}]}} without the formatting ```json ``` tags. The confidence rating should be a value between 0 and 1. The pdf is blackrock fund details by country, then country, there is a total for each country don't take that in the json"),contents=f"{text}")
        try:
            clean = re.sub(r"```(?:json)?\\n?|```", "", response.text).strip()
            clean = clean.replace("'", '"')
            return json.loads(clean)
        except json.JSONDecodeError as e:
            print(e.msg)
