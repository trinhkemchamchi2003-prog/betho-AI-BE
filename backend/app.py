"""
RAG Chatbot API Application
FastAPI application for AI-powered chatbot with RAG capabilities
"""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import chatbot, analytics, auth
from .middleware.auth_middleware import AuthMiddleware
from .config.config import APP_NAME, APP_VERSION
from backend.config.logging import setup_logging
from backend.database.connection import check_db_connection

setup_logging()
logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="AI-powered chatbot with Retrieval-Augmented Generation (RAG) using Groq Llama 3.3 70B and Pinecone",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update with specific origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# AUTH middleware (add separately)
app.add_middleware(
    AuthMiddleware,
    exempt_paths={
        "/", "/health",
        "/docs", "/redoc", "/openapi.json",
        "/api/v1/auth/login",
        "/api/v1/auth/register",
    },
    protected_prefixes=(
        "/api/v1/chatbot",
        "/api/v1/analytics",
        # "/api/v1/auth",
    ),
)

app.include_router(chatbot.router, prefix="/api/v1/chatbot", tags=["chatbot"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["analytics"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])


@app.get("/", tags=["root"])
async def root():
    return {
        "name": APP_NAME,
        "version": APP_VERSION,
        "description": "RAG Chatbot API with Groq Llama 3.3 70B and Pinecone",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["monitoring"])
async def health_check():
    return {"service": APP_NAME, "status": "running", "version": APP_VERSION}


@app.on_event("startup")
async def startup_event():
    await check_db_connection()
    print(f"{APP_NAME} v{APP_VERSION} started")


@app.on_event("shutdown")
async def shutdown_event():
    try:
        print(f"{APP_NAME} shutdown")
    except Exception:
        pass
