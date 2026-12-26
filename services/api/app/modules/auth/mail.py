"""Deliver the two messages only to the local development inbox."""

import smtplib
from email.message import EmailMessage

from app.core.config import Settings


def deliver(settings: Settings, recipient: str, subject: str, body: str) -> None:
    if settings.app_env not in {"local", "test"} or (settings.smtp_host, settings.smtp_port) != (
        "mailpit",
        1025,
    ):
        raise RuntimeError("Invitation delivery requires local Mailpit")
    message = EmailMessage()
    message["From"] = "portal@example.test"
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body, cte="8bit")
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=5) as smtp:
        smtp.send_message(message)
