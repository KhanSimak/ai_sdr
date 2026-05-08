from app.services.followup import get_inactive_leads, get_followup_message
from app.services.whatsapp import send_whatsapp
from app.database import SessionLocal
from app import models
from datetime import datetime
from app.services.ai import generate_followup_ai


def run_followup_test():
    db = SessionLocal()

    leads = get_inactive_leads()

    print("🔥 Inactive leads found:", len(leads))

    if not leads:
        print("❌ No inactive leads yet")
        db.close()
        return

    for lead in leads:

        # ❌ Skip if no phone
        if not lead.phone:
            print("❌ Missing phone, skipping...")
            continue

        # 📜 Get history
        history_msgs = (
           db.query(models.Message)
          .filter(models.Message.lead_id == lead.id)
          .order_by(models.Message.created_at.desc())
          .limit(20)
          .all()
        )

        history_text = "\n".join(
            [str(m.content) for m in history_msgs if m.content]
        )

        # 🤖 Generate follow-up
        msg = generate_followup_ai(
            history_text,
            lead.lead_type or "cold"
        )

        if not msg:
            msg = "Hey, wanted to follow up — let me know your thoughts 🙂"

        # 📤 SEND WHATSAPP
        send_whatsapp(lead.phone, msg)
        print(f"✅ SENT to {lead.phone}: {msg}")

        # 💾 Save in DB
        new_msg = models.Message(
            content=msg,
            sender="ai",
            lead_id=lead.id
        )
        db.add(new_msg)

        # 📝 Update lead
        lead.followup_count += 1
        lead.last_followup_sent = datetime.utcnow()

        db.commit()

    db.close()
    print("✅ Follow-up process completed")


if __name__ == "__main__":
    run_followup_test()