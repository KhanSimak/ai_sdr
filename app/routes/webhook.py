from fastapi import APIRouter, Request
from fastapi.responses import Response
from app.database import SessionLocal
from app import models
from app.services.ai import get_ai_reply, analyze_lead
import html

router = APIRouter()
def normalize_phone(phone):
    if not phone:
        return phone

    phone = phone.replace("whatsapp:", "").strip()

    if not phone.startswith("+"):
        phone = "+91" + phone  # adjust if needed

    return phone

@router.post("/webhook")
async def whatsapp_webhook(request: Request):
    db = SessionLocal()

    try:
        form = await request.form()

        user_message = form.get("Body")
        phone = normalize_phone(form.get("From"))

        # fallback JSON (Postman)
        if not user_message:
            try:
                data = await request.json()
                user_message = data.get("message")
                phone = data.get("phone")
            except:
                pass

        print("DEBUG MESSAGE:", user_message)
        print("DEBUG PHONE:", phone)

        # ✅ FIXED VALIDATION
        if not user_message or not phone:
            return {"error": "Missing message or phone"}

        print(f"📩 Incoming from {phone}: {user_message}")

        # 🔍 Find or create lead
        lead = db.query(models.Lead).filter_by(phone=phone).first()

        if not lead:
            lead = models.Lead(
                name="Unknown",
                phone=phone,
                stage="new",
                lead_type="cold"
            )
            db.add(lead)
            db.commit()
            db.refresh(lead)

        # 💾 Save user message
        msg = models.Message(
            lead_id=lead.id,
            content=user_message,
            sender="user"
        )
        db.add(msg)

        # 🛑 RESET FOLLOW-UP
        lead.last_followup_sent = None
        lead.followup_count = 0

        # 🤖 BUILD HISTORY
        history_msgs = (
            db.query(models.Message)
            .filter(models.Message.lead_id == lead.id)
            .order_by(models.Message.created_at.desc())
            .limit(30)
            .all()
        )

        history = list(reversed(history_msgs))
        ai_reply = get_ai_reply(user_message, history_msgs) or "Sorry, something went wrong."
        print("AI REPLY:", ai_reply)

        # 💾 Save AI reply
        ai_msg = models.Message(
            lead_id=lead.id,
            content=ai_reply,
            sender="ai"
        )
        db.add(ai_msg)

        # 🧠 ANALYZE LEAD
        analysis = analyze_lead(user_message)

        lead.lead_type = analysis.get("lead_type", "cold")

        if lead.stage == "new":
            lead.stage = "contacted"

        if analysis.get("intent") == "ready":
            lead.stage = "qualified"

        db.commit()

        # ✅ SAFE TWILIO RESPONSE
        safe_reply = html.escape(ai_reply)

        twiml = f"""
<Response>
    <Message>{safe_reply}</Message>
</Response>
"""

        return Response(content=twiml, media_type="application/xml")

    except Exception as e:
        print("❌ Webhook Error:", e)
        return {"error": str(e)}

    finally:
        db.close()