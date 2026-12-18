import logging
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Customer, Conversation, Message, Escalation
from schemas import ChatRequest, ChatResponse, HistoryResponse, MessageOut
from services.ai_service import classify_message, generate_reply
from services.memory_service import recall_memories, retain_memory

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Chat"])

@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    customer = db.get(Customer, payload.customer_id)
    if not customer:
        customer = Customer(id=payload.customer_id, email=payload.customer_email)
        db.add(customer)
        db.flush()
    elif payload.customer_email and not customer.email:
        customer.email = payload.customer_email

    conversation_id = payload.conversation_id or str(uuid4())
    conversation = db.get(Conversation, conversation_id)
    if not conversation:
        conversation = Conversation(id=conversation_id, customer_id=customer.id)
        db.add(conversation)
        db.flush()
    elif conversation.customer_id != customer.id:
        raise HTTPException(status_code=403, detail="Conversation does not belong to this customer")

    history = [{"role": m.role, "content": m.content}
               for m in db.query(Message).filter_by(conversation_id=conversation_id)
               .order_by(Message.created_at.asc()).all()]
    db.add(Message(conversation_id=conversation_id, role="user", content=payload.message))
    db.flush()

    try:
        classification = classify_message(payload.message)
        memories = recall_memories(payload.customer_id, payload.message)
        reply = generate_reply(payload.message, classification["category"], history, memories)
    except Exception as exc:
        db.rollback()
        logger.exception("Chat processing failed")
        raise HTTPException(status_code=502, detail="AI or memory service is temporarily unavailable") from exc

    conversation.category = classification["category"]
    should_escalate = classification["requires_human"]
    escalation_reason = classification["reason"] if should_escalate else None
    db.add(Message(conversation_id=conversation_id, role="assistant", content=reply))
    if should_escalate:
        conversation.escalated = True
        conversation.status = "escalated"
        db.add(Escalation(conversation_id=conversation_id, reason=escalation_reason))
    db.commit()

    try:
        retain_memory(payload.customer_id, f"Customer said: {payload.message}\nNEXORA replied: {reply}")
    except Exception:
        logger.exception("Could not retain conversation memory")

    return ChatResponse(
        conversation_id=conversation_id,
        category=classification["category"],
        response=reply,
        escalated=should_escalate,
        escalation_reason=escalation_reason,
    )

@router.get("/chat/history/{conversation_id}", response_model=HistoryResponse)
def history(conversation_id: str, db: Session = Depends(get_db)):
    conversation = db.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = db.query(Message).filter_by(conversation_id=conversation_id).order_by(Message.created_at.asc()).all()
    return HistoryResponse(conversation_id=conversation_id, messages=[MessageOut.model_validate(m) for m in messages])
