import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import ai, auth, calls, campaigns, chatbots, contacts, conversations, dashboard, team, webhooks

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

app = FastAPI(title="WhatsApp Automation Platform", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_prefix = "/api"

app.include_router(auth.router, prefix=api_prefix)
app.include_router(team.router, prefix=api_prefix)
app.include_router(contacts.router, prefix=api_prefix)
app.include_router(conversations.router, prefix=api_prefix)
app.include_router(chatbots.router, prefix=api_prefix)
app.include_router(campaigns.router, prefix=api_prefix)
app.include_router(ai.router, prefix=api_prefix)
app.include_router(ai.knowledge_router, prefix=api_prefix)
app.include_router(calls.router, prefix=api_prefix)
app.include_router(webhooks.router, prefix=api_prefix)
app.include_router(dashboard.router, prefix=api_prefix)
app.include_router(dashboard.ws_router, prefix=api_prefix)

# Rota pública de rastreio de campanhas (sem prefixo /api)
app.include_router(campaigns.public_router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": app.version}


@app.get("/")
def root() -> dict:
    return {
        "name": "WhatsApp Automation Platform",
        "docs": "/docs",
        "health": "/health",
    }
