from fastapi import APIRouter
from app.database import SessionLocal
from app import models

router = APIRouter()


@router.get("/leads")
def get_leads():
    db = SessionLocal()

    leads = db.query(models.Lead).all()

    result = []

    for lead in leads:
        last_msg = (
            db.query(models.Message)
            .filter(models.Message.lead_id == lead.id)
            .order_by(models.Message.created_at.desc())
            .first()
        )

        result.append({
            "id": lead.id,
            "phone": lead.phone,
            "stage": lead.stage,
            "lead_type": lead.lead_type,
            "last_message": last_msg.content if last_msg else None
        })

    db.close()
    return result


@router.put("/leads/{lead_id}")
def update_lead(lead_id: int, stage: str):
    db = SessionLocal()

    lead = db.query(models.Lead).filter(models.Lead.id == lead_id).first()

    if not lead:
        return {"error": "Lead not found"}

    lead.stage = stage
    db.commit()

    db.close()
    return {"message": "updated"}