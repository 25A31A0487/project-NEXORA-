import logging
from hindsight_client import Hindsight
from config import settings

logger = logging.getLogger(__name__)
client = Hindsight(
    base_url=settings.hindsight_base_url,
    api_key=settings.hindsight_api_key,
    timeout=30.0,
)

def ensure_bank() -> None:
    # Run once during application startup. If the bank already exists, retain/recall
    # will continue to use it; log the response for operator visibility.
    try:
        client.create_bank(
            bank_id=settings.hindsight_bank_id,
            name="NEXORA Customer Support",
            background="Long-term customer support conversation memories for NEXORA.",
            disposition={"skepticism": 3, "literalism": 3, "empathy": 4},
        )
        logger.info("Hindsight memory bank created")
    except Exception as exc:
        # The bank may already exist. Actual retain/recall errors are not hidden.
        logger.info("Hindsight bank creation returned: %s", exc)

def retain_memory(customer_id: str, content: str) -> None:
    client.retain(
        bank_id=settings.hindsight_bank_id,
        content=f"Customer ID: {customer_id}. {content}",
        context="NEXORA customer support interaction",
        metadata={"customer_id": customer_id},
    )

def recall_memories(customer_id: str, query: str) -> list[str]:
    result = client.recall(
        bank_id=settings.hindsight_bank_id,
        query=f"Customer ID: {customer_id}. {query}",
        budget="low",
    )
    return [item.text for item in result.results]
