"""Outgoing mail. In production SMTP_HOST is set; locally messages are kept in OUTBOX."""
import os
import smtplib
from email.message import EmailMessage

OUTBOX = []


def send(to, subject, body):
    OUTBOX.append({"to": to, "subject": subject, "body": body})
    host = os.environ.get("SMTP_HOST")
    if host:
        msg = EmailMessage()
        msg["To"], msg["From"], msg["Subject"] = to, "no-reply@app.example.com", subject
        msg.set_content(body)
        with smtplib.SMTP(host) as s:
            s.send_message(msg)
