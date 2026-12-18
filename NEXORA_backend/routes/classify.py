from fastapi import APIRouter, HTTPException
from schemas import ClassifyRequest, ClassificationResponse
from services.classification_service import classify_customer_query

router = APIRouter(tags=["Classification"])

@router.post("/classify", response_model=ClassificationResponse)
def classify(payload: ClassifyRequest):
    try:
        return classify_customer_query(payload.message)
    except Exception as exc:
        raise HTTPException(status_code=502, detail="AI classification service failed") from exc
