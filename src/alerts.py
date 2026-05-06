from __future__ import annotations

import os
import smtplib
from email.message import EmailMessage

from .fetchers import Reading


def send_email(subject: str, body: str) -> None:
    host = os.environ["SMTP_HOST"]
    port = int(os.environ.get("SMTP_PORT", "587"))
    user = os.environ["SMTP_USER"]
    password = os.environ["SMTP_PASSWORD"]
    sender = os.environ.get("ALERT_FROM", user)
    recipient = os.environ["ALERT_TO"]

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient
    msg.set_content(body)

    with smtplib.SMTP(host, port, timeout=30) as s:
        s.starttls()
        s.login(user, password)
        s.send_message(msg)


def format_alert(reading: Reading, zone: str, low: float, high: float) -> tuple[str, str]:
    emoji = "🔻" if zone == "low" else "🚨"
    direction = f"below {low}" if zone == "low" else f"above {high}"
    subject = f"{emoji} {reading.name} {reading.value:.2f} ({reading.label}) — {direction}"
    body = (
        f"{reading.name} crossed {direction}.\n\n"
        f"  Value:     {reading.value:.2f}\n"
        f"  Label:     {reading.label}\n"
        f"  Timestamp: {reading.timestamp.isoformat()}\n"
        f"  Thresholds: low={low}, high={high}\n"
    )
    return subject, body
