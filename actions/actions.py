# actions/actions.py
from typing import Any, Dict, List, Text
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet
from actions.services import create_product_service


class ActionConsultProduct(Action):
    def name(self) -> Text:
        return "action_consult_product"

    def __init__(self):
        self.service = create_product_service()

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        try:
            product_code = tracker.latest_message.get('text', '').strip()
            if not product_code or not all(char.isalnum() or char in ['-', '_'] for char in product_code):
                dispatcher.utter_message(text="Por favor, ingresa un código válido (ejemplo: LC1D12F7).")
                return []

            product = self.service.consult_product(product_code)
            if product:
                response = (
                    f"Producto encontrado:\n"
                    f"- Nombre: {product['name']}\n"
                    f"- Stock: {product['qty_available']}\n"
                    f"- Precio: S/{product['list_price']:.2f}\n"
                    f"- Código: {product['default_code']}\n"
                    f"¿Deseas agregar este producto a la cotización? (sí/no)"
                )
                dispatcher.utter_message(text=response)
                return [SlotSet("last_product", product)]
            else:
                dispatcher.utter_message(text=f"No se encontró producto con el código '{product_code}'.")
                return []
        except Exception as e:
            dispatcher.utter_message(text="Error al consultar los productos. Intenta de nuevo más tarde.")
            return []


class ActionAddToQuote(Action):
    def name(self) -> Text:
        return "action_add_to_quote"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        last_product = tracker.get_slot("last_product")
        if not last_product:
            dispatcher.utter_message(text="No se pudo identificar el producto para agregar. Por favor, ingresa un código de producto.")
            return [SlotSet("last_product", None)]

        quoted_products = tracker.get_slot("quoted_products") or []
        quoted_products.append({
            "code": last_product['default_code'],
            "name": last_product['name'],
            "stock": last_product['qty_available'],
            "price": last_product['list_price'],
            "quantity": 1
        })
        dispatcher.utter_message(text="Producto agregado. ¿Deseas agregar otro producto? (sí/no)")
        return [SlotSet("quoted_products", quoted_products), SlotSet("last_product", None)]


class ActionGenerateQuote(Action):
    def name(self) -> Text:
        return "action_generate_quote"

    def __init__(self):
        self.service = create_product_service()

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        quoted_products = tracker.get_slot("quoted_products") or []
        if not quoted_products:
            dispatcher.utter_message(text="No se han cotizado productos.")
            return []

        try:
            partner_id = 216  # Cliente genérico
            quote = self.service.create_quote(quoted_products, partner_id)
            order_name = quote["name"]
            order_id = quote["id"]
            token = quote.get("access_token")
            # url = f"https://ghlingenieros.com/my/orders/{order_id}?access_token={token}"
            url = f'https://ghlingenieros.com{quote.get("public_url")}'

            dispatcher.utter_message(text=f"✅ Cotización generada: *{order_name}*\nPuedes verla en: {url}")
            return [SlotSet("quoted_products", []), SlotSet("last_product", None)]
        except Exception as e:
            dispatcher.utter_message(text="⚠️ Ocurrió un error al generar la cotización.")
            return []