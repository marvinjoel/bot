from abc import ABC, abstractmethod
from typing import Dict, Any


class MessageClient(ABC):
    @abstractmethod
    def send_message(self, to: str, message: str) -> Dict[str, Any]:
        """Envía un mensaje a un número de teléfono específico.

        Args:
            to (str): El número de destino en formato E.164 (ej. +51936546123).
            message (str): El texto del mensaje a enviar.

        Returns:
            Dict[str, Any]: Un diccionario con el estado ('success' o 'error') y el SID del mensaje.
        """
        pass