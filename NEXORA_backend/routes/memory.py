from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from schemas import MemoryRequest, RecallRequest
from services.memory_service import retain_memory, recall_memories

router = APIRouter(prefix="/memory", tags=["Memory"])

class MemoryResult(BaseModel):
    status: str

class RecallResult(BaseModel):
    memories: list[str]

@router.post("/retain", response_model=MemoryResult)
def retain(payload: MemoryRequest):
    try:
        retain_memory(payload.customer_id, payload.content)
        return {"status": "stored"}
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Hindsight memory storage failed") from exc

@router.post("/recall", response_model=RecallResult)
def recall(payload: RecallRequest):
    try:
        return {"memories": recall_memories(payload.customer_id, payload.query)}
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Hindsight memory retrieval failed") from exc
