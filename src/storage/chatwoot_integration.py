import requests
import os
from typing import Optional, List
from storage.chatwoot_repository import IChatwootIntegration


class ChatwootIntegration(IChatwootIntegration):
    BASE_URL = "https://chatwoot.ghlingenieros.com"

    @staticmethod
    def save_to_chatwoot(sender: str, message: str, response: str, timestamp: str, api_key: str, account_id: str) -> bool:
        try:
            headers = {"api_access_token": api_key, "Content-Type": "application/json"}

            test_url = f"{ChatwootIntegration.BASE_URL}/api"
            test_response = requests.get(test_url, headers=headers)
            if test_response.status_code not in [200, 204]:
                if test_response.status_code in [401, 403]:
                    print(f"Respuesta de error: {test_response.text}")
                return False

            contact = ChatwootIntegration._get_or_create_contact(sender, api_key, account_id, headers)
            if not contact:
                print("No se pudo obtener o crear el contacto en Chatwoot.")
                return False

            conversation = ChatwootIntegration._get_or_create_conversation(contact["id"], api_key, account_id, headers)
            if not conversation:
                print("No se pudo obtener o crear la conversación en Chatwoot.")
                return False

            payload = {
                "content": f"Mensaje de Usuario: {message}\nRespuesta del Bot: {response}",
                "message_type": "outgoing"
            }
            response_api = requests.post(
                f"{ChatwootIntegration.BASE_URL}/api/v1/accounts/{account_id}/conversations/{conversation['id']}/messages",
                json=payload,
                headers=headers
            )
            if response_api.status_code in [200, 201]:
                print("Mensaje guardado exitosamente en Chatwoot.")
                return True
            else:
                print(f"Error al guardar mensaje en Chatwoot. Respuesta: {response_api.text}")
                return False
        except Exception as e:
            print(f"Error inesperado al guardar en Chatwoot: {str(e)}")
            return False

    @staticmethod
    def get_chatwoot_conversation(sender: str, api_key: str, account_id: str) -> List[dict]:
        try:
            headers = {"api_access_token": api_key, "Content-Type": "application/json"} # token de Bot

            test_url = f"{ChatwootIntegration.BASE_URL}/api"
            test_response = requests.get(test_url, headers=headers)
            print(f"Chequeo API en {test_url}: Código {test_response.status_code}")
            if test_response.status_code not in [200, 204]:
                print(f"Error: La API en {test_url} no está disponible o la autenticación falló. Código: {test_response.status_code}")
                if test_response.status_code in [401, 403]:
                    print(f"Respuesta de error: {test_response.text}")
                return []

            contact = ChatwootIntegration._get_or_create_contact(sender, api_key, account_id, headers)
            if not contact:
                print("No se pudo obtener o crear el contacto para obtener la conversación.")
                return []
            params = {"contact_id": contact["id"]}
            response = requests.get(
                f"{ChatwootIntegration.BASE_URL}/api/v1/accounts/{account_id}/conversations",
                headers=headers,
                params=params
            )
            if response.status_code == 200 and response.json().get("payload"):
                return response.json()["payload"]
            else:
                print(f"No se encontraron conversaciones o hubo un error. Respuesta: {response.text}")
            return []
        except Exception as e:
            print(f"Error inesperado al obtener conversación de Chatwoot: {str(e)}")
            return []

    @staticmethod
    def _get_or_create_contact(sender: str, api_key: str, account_id: str, headers: dict) -> Optional[dict]:
        phone_number = f"+{sender}" if not sender.startswith("+") else sender

        print(f"Buscando contacto por número completo: {phone_number}")
        list_response = requests.get(
            f"{ChatwootIntegration.BASE_URL}/api/v1/accounts/{account_id}/contacts",
            headers=headers
        )
        if list_response.status_code == 200 and list_response.json().get("payload"):
            for contact_data in list_response.json()["payload"]:
                if contact_data.get("phone_number") == phone_number:
                    print(f"✅ Contacto encontrado: {contact_data['id']}")
                    return contact_data

        print("⚠️ Contacto no encontrado, intentando crear uno nuevo.")
        payload = {
            "name": sender,
            "phone_number": phone_number,
            "identifier": phone_number
        }
        response = requests.post(
            f"{ChatwootIntegration.BASE_URL}/api/v1/accounts/{account_id}/contacts",
            json=payload,
            headers=headers
        )

        if response.status_code in [200, 201]:
            print("✅ Contacto creado exitosamente.")
            return response.json().get("payload", {}).get("contact")

        elif response.status_code == 422 and "has already been taken" in response.text:
            print("ℹ️ El contacto ya existe (422), reintentando búsqueda por listado.")
            list_response = requests.get(
                f"{ChatwootIntegration.BASE_URL}/api/v1/accounts/{account_id}/contacts",
                headers=headers
            )
            if list_response.status_code == 200 and list_response.json().get("payload"):
                for contact_data in list_response.json()["payload"]:
                    if contact_data.get("phone_number") == phone_number:
                        print(f"✅ Contacto encontrado tras 422: {contact_data['id']}")
                        return contact_data

        print(f"❌ Error al crear o encontrar contacto: {response.text}")
        return None

    @staticmethod
    def _get_or_create_conversation(contact_id: str, api_key: str, account_id: str, headers: dict) -> Optional[dict]:
        INBOX_ID = os.getenv("INBOX_ID")
        try:
            response = requests.get(
                f"{ChatwootIntegration.BASE_URL}/api/v1/accounts/{account_id}/contacts/{contact_id}/conversations",
                headers=headers
            )

            if response.status_code == 200:
                conversations = response.json().get("payload", [])
                for conv in conversations:
                    if str(conv.get("inbox_id")) == str(INBOX_ID):
                        print(f"✅ Conversación existente encontrada: {conv['id']} en inbox {INBOX_ID}")

                        if conv.get("status") in ["resolved", "closed"]:
                            conversation_id = conv["id"]
                            reopen_url = f"{ChatwootIntegration.BASE_URL}/api/v1/accounts/{account_id}/conversations/{conversation_id}/toggle_status"
                            reopen_response = requests.post(reopen_url, headers=headers)
                            if reopen_response.status_code not in [200, 201]:
                                print(f"⚠️ No se pudo reabrir la conversación {conversation_id}")
                        return conv

            print(f"📭 No se encontró conversación para contacto {contact_id} en inbox {INBOX_ID}, creando nueva.")
            payload = {
                "inbox_id": INBOX_ID,
                "contact_id": contact_id
            }
            create_response = requests.post(
                f"{ChatwootIntegration.BASE_URL}/api/v1/accounts/{account_id}/conversations",
                json=payload, headers=headers
            )
            print(f"POST conversación: Código {create_response.status_code}, Respuesta: {create_response.text}")
            if create_response.status_code in [200, 201]:
                print("✅ Conversación creada exitosamente.")
                return create_response.json()
            else:
                print(f"❌ Error al crear conversación: {create_response.text}")
                return None
        except Exception as e:
            print(f"❌ Error inesperado al obtener o crear conversación: {str(e)}")
            return None
