from services.ai_service import classify_message

def classify_customer_query(message: str) -> dict:
    return classify_message(message)
