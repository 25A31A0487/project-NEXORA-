from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

class ChatRequest(BaseModel):
    customer_id: str = Field(min_length=1, max_length=64)
    message: str = Field(min_length=1, max_length=8000)
    conversation_id: str | None = Field(default=None, max_length=64)
    customer_email: str | None = Field(default=None, max_length=255)

class ChatResponse(BaseModel):
    conversation_id: str
    category: str
    response: str
    escalated: bool
    escalation_reason: str | None = None

class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    role: str
    content: str
    created_at: datetime

class HistoryResponse(BaseModel):
    conversation_id: str
    messages: list[MessageOut]

class MemoryRequest(BaseModel):
    customer_id: str = Field(min_length=1, max_length=64)
    content: str = Field(min_length=1, max_length=8000)

class RecallRequest(BaseModel):
    customer_id: str = Field(min_length=1, max_length=64)
    query: str = Field(min_length=1, max_length=2000)

class ClassifyRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)

class ClassificationResponse(BaseModel):
    category: str
    confidence: float
    requires_human: bool
    reason: str

class EscalationRequest(BaseModel):
    conversation_id: str
    reason: str = Field(min_length=3, max_length=2000)
