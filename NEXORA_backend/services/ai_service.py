import json
import logging
from google import genai
from google.genai import types
from config import settings

logger = logging.getLogger(__name__)
client = genai.Client(api_key=settings.gemini_api_key)

ALLOWED_CATEGORIES = {"complaint", "enquiry", "refund", "technical_support"}

def _generate(prompt: str) -> str:
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.3),
    )
    if not response.text:
        raise RuntimeError("Gemini returned an empty response")
    return response.text.strip()

def classify_message(message: str) -> dict:
    prompt = f'''Classify this customer-support message.
Return ONLY valid JSON with keys category, confidence, requires_human, reason.
category must be one of: complaint, enquiry, refund, technical_support.
confidence must be a number from 0 to 1.
requires_human must be true if the customer explicitly requests a human or the issue needs human review.
Message: {message}'''
    raw = _generate(prompt)
    try:
        start, end = raw.find("{"), raw.rfind("}")
        result = json.loads(raw[start:end + 1])
        category = result.get("category")
        if category not in ALLOWED_CATEGORIES:
            raise ValueError("Unexpected category from model")
        confidence = float(result.get("confidence", 0))
        if not 0 <= confidence <= 1:
            raise ValueError("Invalid confidence")
        return {
            "category": category,
            "confidence": confidence,
            "requires_human": bool(result.get("requires_human", False)),
            "reason": str(result.get("reason", "Needs support review")),
        }
    except (ValueError, TypeError, json.JSONDecodeError) as exc:
        logger.exception("Could not parse Gemini classification")
        raise RuntimeError("AI classification returned an invalid result") from exc

def generate_reply(message: str, category: str, history: list[dict], memories: list[str]) -> str:
    history_text = "\n".join(f'{m["role"]}: {m["content"]}' for m in history[-12:])
    memory_text = "\n".join(f"- {item}" for item in memories)
    prompt = f'''You are NEXORA, a helpful and professional customer-service agent.
Be clear, polite, concise, and honest. Do not invent order details, refund approvals,
account actions, policies, or technical outcomes. If information is missing, ask for it.
If a request requires access to company systems or a human decision, say so clearly.
Category: {category}
Relevant remembered context:
{memory_text or "No relevant memories found."}
Recent conversation:
{history_text or "No previous messages."}
Current customer message: {message}
Write the customer-facing response only.'''
    return _generate(prompt)
