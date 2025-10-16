import requests
import os


class RasaHandler:
    def __init__(self):
        # self.rasa_url = os.getenv("RASA_URL", default="http://localhost:5005/webhooks/rest/webhook")
        self.rasa_url = os.getenv("RASA_URL", default="http://rasa_app:5005/webhooks/rest/webhook")

    def process_message(self, sender: str, message: str) -> str:
        payload = {"sender": sender, "message": message}
        try:
            response = requests.post(self.rasa_url, json=payload)
            response.raise_for_status()
            rasa_response = response.json()
            return rasa_response[0]["text"] if rasa_response else "No entendí tu mensaje."
        except Exception as e:
            return f"Error al procesar el mensaje: {str(e)}"