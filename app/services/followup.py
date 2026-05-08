from datetime import datetime, timedelta
from app.database import SessionLocal
from app import models
from app.services.ai import generate_followup_ai
from app.services.whatsapp import send_whatsapp


def check_and_send_followups():
    print("🚀 FOLLOWUP WORKER RUNNING")

    db = SessionLocal()

    try:
        leads = db.query(models.Lead).all()
        print(f"\n🔍 Checking {len(leads)} leads...\n")

        for lead in leads:
            print(f"➡️ Lead {lead.id} | Phone: {lead.phone}")

            # ❌ Skip if no phone
            if not lead.phone:
                print("❌ No phone, skipping\n")
                continue

            # 📊 Message count (IMPORTANT DEBUG)
            msg_count = db.query(models.Message).filter(
                models.Message.lead_id == lead.id
            ).count()
            print(f"📊 Messages: {msg_count}")

            if msg_count == 0:
                print("❌ No messages found → skipping\n")
                continue

            # 📩 Get last message
            last_msg = (
                db.query(models.Message)
                .filter(models.Message.lead_id == lead.id)
                .order_by(models.Message.created_at.desc())
                .first()
            )

            if not last_msg:
                print("❌ Last message missing → skipping\n")
                continue

            print(f"📝 Last message: {last_msg.content}")
            print(f"🕒 Created at: {last_msg.created_at}")

            # ⏱️ TIME FIX (handle timezone issues safely)
            try:
                time_diff = datetime.now() - last_msg.created_at
            except:
                time_diff = datetime.now() - last_msg.created_at

            print(f"⏳ Time diff: {time_diff}")
            print(f"🔁 Followup count: {lead.followup_count}")

            should_send = False

            # 🔥 RELAXED CONDITIONS (so it actually triggers)
            if lead.followup_count == 0 and time_diff > timedelta(seconds=15):
                should_send = True
            elif lead.followup_count == 1 and time_diff > timedelta(seconds=30):
                should_send = True
            elif lead.followup_count >= 2 and time_diff > timedelta(minutes=1):
                should_send = True

            if not should_send:
                print("⏭️ Not time yet\n")
                continue

            print("⚡ FOLLOW-UP TRIGGERED")

            # 📜 FULL HISTORY
            history_msgs = (
                db.query(models.Message)
                .filter(models.Message.lead_id == lead.id)
                .order_by(models.Message.created_at.asc())
                .all()
            )

            history_text = "\n".join([
                str(m.content) for m in history_msgs if m.content
            ])

            # 🤖 Generate follow-up
            message = generate_followup_ai(
                history_text,
                lead.lead_type or "cold"
            )

            # ❌ Safety
            if not message or message == "None":
                print("❌ Empty AI message → skipping\n")
                continue

            print(f"📤 Sending: {message}")

            # 📲 SEND WHATSAPP
            try:
                send_whatsapp(lead.phone, message)
                print("✅ WhatsApp sent")
            except Exception as e:
                print("❌ WhatsApp failed:", e)
                continue

            # 💾 SAVE MESSAGE
            new_msg = models.Message(
                content=message,
                sender="ai",
                lead_id=lead.id
            )
            db.add(new_msg)

            # 📝 UPDATE LEAD
            lead.followup_count = (lead.followup_count or 0) + 1
            lead.last_followup_sent = datetime.utcnow()

            db.commit()

            print(f"✅ Follow-up completed for {lead.phone}\n")

    except Exception as e:
        print("❌ Scheduler Error:", e)

    finally:
        db.close()


# 🔹 OPTIONAL TEST HELPERS
def get_inactive_leads():
    db = SessionLocal()
    try:
        leads = (
            db.query(models.Lead)
            .filter(models.Lead.last_followup_sent == None)
            .all()
        )
        return leads
    finally:
        db.close()


def get_followup_message(lead):
    return f"Hey {lead.name}, just checking in!"