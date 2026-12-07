import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.debug import router as debug_router

app = FastAPI(
    title="DebugMind AI",
    description="AI-Powered Intelligent Debugging Assistant",
    version="1.0.0"
)

app.include_router(debug_router, prefix="/api")

extra_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
]

allowed_origins = list(dict.fromkeys([
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    *extra_origins,
]))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.get("/")
async def root():
    return {
        "project": "DebugMind AI",
        "message": "Welcome to DebugMind AI",
        "status": "running"
    }


@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "DebugMind AI Backend",
        "version": "1.0.0"
    }
