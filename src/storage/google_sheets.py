import gspread
from oauth2client.service_account import ServiceAccountCredentials
from typing import Dict, Any

from storage.exceptions import ConnectionError, StorageError, DataValidationError
from storage.repository import ConversationRepository


class GoogleSheetsRepository(ConversationRepository):
    def __init__(self, credentials_path: str, spreadsheet_id: str):
        scope: list = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive"
        ]
        try:
            creds = ServiceAccountCredentials.from_json_keyfile_name(credentials_path, scope)
            client = gspread.authorize(creds)
            self.sheet = client.open_by_key(spreadsheet_id).sheet1
        except Exception as e:
            raise ConnectionError(f"Error al conectar con Google Sheets: {str(e)}")

    def save_conversation(self, sender: str, message: str, response: str, timestamp: str) -> Dict[str, Any]:
        if not all([sender, message, response, timestamp]):
            raise DataValidationError("Todos los campos (sender, message, response, timestamp) son obligatorios")
        try:
            self.sheet.append_row([sender, message, response, timestamp])
            return {"status": "success"}
        except Exception as e:
            raise StorageError(f"Error al guardar conversación: {str(e)}")