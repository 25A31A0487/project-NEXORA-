from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Conversation, Escalation
from schemas import EscalationRequest

router = APIRouter(tags=["Escalation"])

@router.post("/escalation")
def create_escalation(payload: EscalationRequest, db: Session = Depends(get_db)):
    conversation = db.get(Conversation, payload.conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    conversation.escalated = True
    conversation.status = "escalated"
    record = Escalation(conversation_id=payload.conversation_id, reason=payload.reason)
    db.add(record)
    db.commit()
    db.refresh(record)
    return {"escalation_id": record.id, "status": record.status}
