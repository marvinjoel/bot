from abc import ABC, abstractmethod
from typing import Dict, Any


class ConversationRepository(ABC):
    @abstractmethod
    def save_conversation(self, sender: str, message: str, response: str, timestamp: str) -> Dict[str, Any]:
        """Guarda una conversación en el repositorio.

        Args:
            sender (str): Número de teléfono del remitente.
            message (str): Mensaje enviado por el usuario.
            response (str): Respuesta del bot.
            timestamp (str): Marca de tiempo de la conversación.

        Returns:
            Dict[str, Any]: Estado de la operación (success/error).
        """
        pass