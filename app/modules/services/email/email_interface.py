from abc import ABC, abstractmethod


class Email(ABC):

    @abstractmethod
    async def send(
        self,
        recipient: str,
        subject: str,
        body: str
    ) -> None:
        pass