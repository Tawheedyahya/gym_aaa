import asyncio
import smtplib
from email.message import EmailMessage

from app.core.config.config import global_settings as settings

from .email_interface import Email


class SMTPEmail(Email):

    async def send(
        self,
        recipient: str,
        subject: str,
        body: str
    ) -> None:

        await asyncio.to_thread(
            self._send_sync,
            recipient,
            subject,
            body
        )

    @staticmethod
    def _send_sync(
        recipient: str,
        subject: str,
        body: str
    ) -> None:

        message = EmailMessage()

        message["Subject"] = subject
        message["From"] = settings.SMTP_EMAIL
        message["To"] = recipient

        message.set_content(body)

        with smtplib.SMTP(
            settings.SMTP_HOST,
            settings.SMTP_PORT
        ) as smtp:

            smtp.starttls()

            smtp.login(
                settings.SMTP_EMAIL,
                settings.SMTP_PASSWORD
            )

            smtp.send_message(message)