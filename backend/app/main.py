from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import chat, config as config_api, session
from app.config import settings
from app.database.db import init_db

app = FastAPI(title="The Lenny Growth Assistant API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "llm_provider": settings.llm_provider}


app.include_router(session.router)
app.include_router(chat.router)
app.include_router(config_api.router)
