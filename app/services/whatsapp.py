from twilio.rest import Client
import os
from dotenv import load_dotenv

load_dotenv()

def send_whatsapp(to, message):
    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")

    client = Client(account_sid, auth_token)

    # ✅ FORCE BOTH SIDES TO WHATSAPP
    from_number = "whatsapp:+14155238886"

    # CLEAN INPUT
    to = to.replace("whatsapp:", "").strip()
    to = f"whatsapp:{to}"

    print("FINAL FROM:", from_number)
    print("FINAL TO:", to)

    message = client.messages.create(
        from_=from_number,
        to=to,
        body=message
    )

    return message.sid