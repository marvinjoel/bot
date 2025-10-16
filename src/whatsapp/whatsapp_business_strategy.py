import os

import requests

from whatsapp.messaging_strategy import MessagingStrategy
from dotenv import load_dotenv

load_dotenv()


class WhatsAppBusinessStrategy(MessagingStrategy):

    def __init__(self):
        self.phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
        self.access_token = os.getenv("WHATSAPP_ACCESS_TOKEN")
        self.api_url = f"https://graph.facebook.com/v20.0/{self.phone_number_id}/messages"
        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }

    def send_message(self, recipient: str, message: str) -> dict:
        payload: dict = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": recipient,
            "type": "text",
            "text": {"body": message}
        }

        try:
            response: requests = requests.post(self.api_url, json=payload, headers=self.headers)
            response.raise_for_status()
            return {"status": "success", "data": response.json()}
        except requests.exceptions.RequestException as e:
            return {"status": "error", "message": str(e)}

    def parse_webhook(self, request_data: dict) -> tuple[str, str]:
        if not request_data or 'entry' not in request_data:
            raise ValueError("Invalid webhook payload: No 'entry' found")

        for entry in request_data['entry']:
            changes = entry.get('changes', [])
            for change in changes:
                value = change.get('value', {})

                if 'messages' in value:
                    messages = value.get('messages', [])
                    for msg in messages:
                        sender = msg.get('from', '').replace('whatsapp:', '')
                        text = msg.get('text', {}).get('body', '')
                        if sender and text:
                            return sender, text

                elif 'statuses' in value:
                    statuses = value.get('statuses', [])
                    for status in statuses:
                        sender = status.get('recipient_id', '')
                        if sender:
                            return sender, ""
        raise ValueError("No valid message or status found in webhook payload")