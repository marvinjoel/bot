from abc import ABC, abstractmethod


class MessagingStrategy(ABC):

    @abstractmethod
    def send_message(self, recipient: str, message: str) -> dict:
        pass

    @abstractmethod
    def parse_webhook(self, request_data: dict) -> tuple[str, str]:
        pass


class MessagingContext:

    def __init__(self, strategy: MessagingStrategy):
        self._strategy = strategy

    def send_message(self, recipient: str, message: str) -> dict:
        return self._strategy.send_message(recipient, message)

    def parse_webhook(self, request_data: dict) -> tuple[str, str]:
        return self._strategy.parse_webhook(request_data)