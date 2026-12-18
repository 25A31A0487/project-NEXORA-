import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import Base, engine
from config import settings
from routes import chat, memory, classify, escalation
from services.memory_service import ensure_bank, client as hindsight_client

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    ensure_bank()
    yield
    hindsight_client.close()

app = FastAPI(
    title=f"{settings.app_name} API",
    description="AI-powered customer support backend for NEXORA.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(memory.router)
app.include_router(classify.router)
app.include_router(escalation.router)

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "service": settings.app_name}
