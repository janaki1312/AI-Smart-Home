
import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


def send_email_alert(subject, message):
    sender = os.getenv("EMAIL_ADDRESS")
    password = os.getenv("EMAIL_APP_PASSWORD")
    receiver = os.getenv("ALERT_RECEIVER")

    if not sender or not password or not receiver:
        print("Email configuration missing. Check your .env file.")
        return False

    email = EmailMessage()
    email["From"] = sender
    email["To"] = receiver
    email["Subject"] = subject
    email.set_content(message)

    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as server:
            server.starttls()
            server.login(sender, password)
            server.send_message(email)

        print("Email notification sent successfully!")
        return True

    except Exception as error:
        print("Email notification failed:", error)
        return False


if __name__ == "__main__":
    send_email_alert(
        "Smart Home Test Alert",
        "Your AI Smart Home notification system is working!"
    )
