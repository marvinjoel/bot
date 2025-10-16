import os
from twilio.rest import Client
from typing import Dict, Any
from dotenv import load_dotenv
from whatsapp.message_client import MessageClient

load_dotenv()


class TwilioClient(MessageClient):
    def __init__(self):
        self.account_sid: str = os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token: str = os.getenv("TWILIO_AUTH_TOKEN")
        self.whatsapp_number: str = os.getenv("TWILIO_WHATSAPP_NUMBER")
        self.client: Client = Client(self.account_sid, self.auth_token)

    def send_message(self, to: str, message: str) -> Dict[str, Any]:
        try:
            message = self.client.messages.create(
                body=message,
                from_=self.whatsapp_number,
                to=f"whatsapp:{to}"
            )
            return {"status": "success", "message_sid": message.sid}
        except Exception as e:
            return {"status": "error", "message": str(e)}