import os
import requests
from dotenv import load_dotenv
import smtplib
from email.message import EmailMessage

load_dotenv()
TOPIC = os.getenv("NTFY_TOPIC")
GMAIL_USER = os.getenv("GMAIL_USER")
GMAIL_PASSWORD = os.getenv("GMAIL_PASSWORD")
DEV_USER_EMAIL = os.getenv("DEV_USER_EMAIL")

TIMEOUT = 10


def send_email(to, subject, body):
    msg = EmailMessage()                       
    msg["From"] = f"Table Alert Bot <{GMAIL_USER}>"
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)                    

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=TIMEOUT) as smtp:
        smtp.login(GMAIL_USER, GMAIL_PASSWORD)
        smtp.send_message(msg)

# def send_ntfy(message, title= None, priority= "default", tags =None):
#     headers = {}
#     if title:
#         headers["Title"] = title
#     if priority:
#         headers["Priority"] = priority          
#     if tags:
#         headers["Tags"] = ",".join(tags)       

#     resp = requests.post(
#         f"https://ntfy.sh/{TOPIC}",
#         data= message.encode("utf-8"),
#         headers= headers,
#         timeout= TIMEOUT,
#     )
#     resp.raise_for_status()


if __name__ == "__main__":
   #send("Test from table-alert-bot", title="Hello", tags=["fork_and_knife"])
    send_email(DEV_USER_EMAIL, "Test from table-alert-bot", "Email works!!!!")
