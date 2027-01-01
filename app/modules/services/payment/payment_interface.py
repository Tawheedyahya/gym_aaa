from abc import ABC, abstractmethod


class PaymentGateway(ABC):

    @abstractmethod
    async def create_payment(self, amount: float, currency: str):
        pass

    @abstractmethod
    async def verify_webhook(self, payload: bytes, signature: str) -> bool:
        pass

    @abstractmethod
    async def parse_webhook(self, payload: bytes) -> dict:
        pass

    @abstractmethod
    async def refund_payment(self, payment_id: str, amount: float):
        pass