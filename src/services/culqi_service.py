from culqi.client import Culqi
from culqi.resources import Charge

import os


class CulqiService:

    def __init__(self):
        self.culqi = Culqi(
            public_key=os.getenv("CULQI_PUBLIC_KEY"),
            private_key=os.getenv("CULQI_PRIVATE_KEY")
        )

    def create_payment_link(self, amount: float, email: str, description: str) -> str:
        charge = Charge(client=self.culqi)
        data = {
            "amount": int(amount * 100),
            "currency_code": "PEN",
            "email": email,
            "description": description,
            "source_id": "checkout",
            "metadata": {"user_phone": email}
        }

        response = charge.create(data=data)
        return response["payment_url"]