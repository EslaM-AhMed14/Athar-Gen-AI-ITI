from dotenv import load_dotenv
import os
import smtplib
from email.message import EmailMessage
load_dotenv(override=True)

USE_EMAIL = os.getenv("USE_EMAIL", "false").lower() == "true"
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_SMTP_SERVER = os.getenv("EMAIL_SMTP_SERVER")
EMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")


def send_email(subject: str, body: str) -> dict:
    """ Plain code, not an agent, so the returned status is always the real one """
    if not USE_EMAIL:
        return {"status": "simulated", "detail": "USE_EMAIL=false, nothing was sent"}
    msg = EmailMessage()
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = EMAIL_ADDRESS
    msg["Subject"] = subject
    msg.set_content(body)
    try:
        with smtplib.SMTP(EMAIL_SMTP_SERVER, 587) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_APP_PASSWORD)
            server.send_message(msg)
        return {"status": "sent", "detail": f"sent to {EMAIL_ADDRESS}"}
    except Exception as exc:
        return {"status": "failed", "detail": f"{type(exc).__name__}: {exc}"}
