import os
import requests
from dotenv import load_dotenv

load_dotenv()
TOPIC = os.getenv("NTFY_TOPIC")
TIMEOUT = 10

def send(message, title= None, priority= "default", tags =None):
    headers = {}
    if title:
        headers["Title"] = title
    if priority:
        headers["Priority"] = priority          
    if tags:
        headers["Tags"] = ",".join(tags)       

    resp = requests.post(
        f"https://ntfy.sh/{TOPIC}",
        data= message.encode("utf-8"),
        headers= headers,
        timeout= TIMEOUT,
    )
    resp.raise_for_status()

#if __name__ == "__main__":
   #send("Test from table-alert-bot", title="Hello", tags=["fork_and_knife"])