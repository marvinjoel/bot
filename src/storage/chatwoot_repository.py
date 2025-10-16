from abc import abstractmethod
from typing import List


class IChatwootIntegration:
    @staticmethod
    @abstractmethod
    def save_to_chatwoot(sender: str, message: str, response: str, timestamp: str, api_key: str, account_id: str) -> bool:
        pass

    @staticmethod
    @abstractmethod
    def get_chatwoot_conversation(sender: str, api_key: str, account_id: str) -> List[dict]:
        pass