from datetime import datetime

from fastapi import FastAPI, Request, HTTPException, Query
from fastapi import Response

from services.culqi_service import CulqiService
from storage.chatwoot_integration import ChatwootIntegration
from storage.exceptions import DataValidationError, StorageError
from storage.google_sheets import GoogleSheetsRepository
from whatsapp.twilio_client import TwilioClient
from bot.rasa_handler import RasaHandler
from whatsapp.messaging_strategy import MessagingContext
from whatsapp.whatsapp_business_strategy import WhatsAppBusinessStrategy
from dotenv import load_dotenv
import os

load_dotenv()


app = FastAPI()
chatwoot_api_key = os.getenv("CHATWOOT_API_KEY")
chatwoot_account_id = os.getenv("CHATWOOT_ACCOUNT_ID")
if not chatwoot_api_key or not chatwoot_account_id:
    raise ValueError("CHATWOOT_API_KEY y CHATWOOT_ACCOUNT_ID deben estar definidos en .env")


rasa_handler = RasaHandler()
messaging_context = MessagingContext(WhatsAppBusinessStrategy())
verify_token = os.getenv("WHATSAPP_VERIFY_TOKEN", default="mi_token_secreto")
# sheets_repo = GoogleSheetsRepository(
#     credentials_path="credentials.json",
#     spreadsheet_id=os.getenv("GOOGLE_SHEETS_SPREADSHEET_ID")
# )


@app.get("/webhook")
async def verify_webhook(
    hub_mode: str = Query(..., alias="hub.mode"),
    hub_verify_token: str = Query(..., alias="hub.verify_token"),
    hub_challenge: str = Query(..., alias="hub.challenge")
):
    if hub_mode == "subscribe" and hub_verify_token == "mi_token_secreto":
        return Response(content=hub_challenge, media_type="text/plain")
    raise HTTPException(status_code=403, detail="Verification failed")


@app.post("/webhook")
async def whatsapp_webhook(request: Request):
    data = await request.json()
    try:
        sender, message = messaging_context.parse_webhook(data)
        if message:
            response_text = rasa_handler.process_message(sender, message)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            try:
                # sheets_repo.save_conversation(sender, message, response_text, timestamp) # google sheets comentado
                if not ChatwootIntegration.save_to_chatwoot(sender, message, response_text, timestamp, chatwoot_api_key,
                                                            chatwoot_account_id):
                    print("Fallo al guardar en Chatwoot")
            except DataValidationError as e:
                raise HTTPException(status_code=400, detail=str(e))
            except StorageError as e:
                raise HTTPException(status_code=500, detail="Error al guardar la conversación")
            messaging_context.send_message(sender, response_text)
        else:
            print(f"Received status update for sender: {sender}")
        return {"status": "ok"}
    except ValueError as e:
        print(f"Error parsing webhook: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Invalid webhook data: {str(e)}")
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

# from whatsapp.meta_client import MetaClient
#
# client: MetaClient = MetaClient()
# response: client = client.send_message(to="+51936546123", message="¡Hola desde Twilio Sandbox!")
# print(response)