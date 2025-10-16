import pytest
from storage.google_sheets import GoogleSheetsRepository
from storage.exceptions import ConnectionError, DataValidationError
from oauth2client.service_account import ServiceAccountCredentials
import gspread
from unittest.mock import MagicMock


# Test para simular un error de conexión
def test_connection_error(monkeypatch):
    def mock_from_json_keyfile_name(*args, **kwargs):
        raise Exception("Simulated connection error")
    monkeypatch.setattr(ServiceAccountCredentials, "from_json_keyfile_name", mock_from_json_keyfile_name)
    with pytest.raises(ConnectionError) as exc_info:
        GoogleSheetsRepository("fake_credentials.json", "fake_spreadsheet_id")
    assert "Simulated connection error" in str(exc_info.value)


# Test para validar datos (mockeamos toda la conexión a Google Sheets)
def test_data_validation_error(mocker):
    # Mockeamos la creación de credenciales y el cliente
    mock_creds = MagicMock()
    mocker.patch.object(ServiceAccountCredentials, "from_json_keyfile_name", return_value=mock_creds)
    mock_client = MagicMock()
    mocker.patch.object(gspread, "authorize", return_value=mock_client)
    mock_spreadsheet = MagicMock()
    mock_client.open_by_key.return_value = mock_spreadsheet
    mock_spreadsheet.sheet1 = MagicMock()

    repo = GoogleSheetsRepository("dummy_credentials.json", "dummy_spreadsheet_id")
    with pytest.raises(DataValidationError) as exc_info:
        repo.save_conversation("", "mensaje", "respuesta", "2025-05-16 15:30:00")
    assert "Todos los campos" in str(exc_info.value)


# Test para un guardado exitoso (mockeamos toda la conexión)
def test_successful_save(mocker):
    # Mockeamos la creación de credenciales y el cliente
    mock_creds = MagicMock()
    mocker.patch.object(ServiceAccountCredentials, "from_json_keyfile_name", return_value=mock_creds)
    mock_client = MagicMock()
    mocker.patch.object(gspread, "authorize", return_value=mock_client)
    mock_spreadsheet = MagicMock()
    mock_client.open_by_key.return_value = mock_spreadsheet
    mock_sheet = MagicMock()
    mock_spreadsheet.sheet1 = mock_sheet

    repo = GoogleSheetsRepository("dummy_credentials.json", "dummy_spreadsheet_id")
    result = repo.save_conversation("user123", "hola", "¡hola!", "2025-05-16 15:30:00")
    assert result == {"status": "success"}
    mock_sheet.append_row.assert_called_once_with(["user123", "hola", "¡hola!", "2025-05-16 15:30:00"])