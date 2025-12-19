from __future__ import annotations
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.certificates import router as certs_router
from app.api.v1.auth import router as auth_router
from app.core.config import settings
from app.utils import s3_client  # ensure client init and bucket check

logger = logging.getLogger(__name__)

app = FastAPI(title="Authenticity Validator for Academia")

@app.on_event("startup")
async def startup_event():
    logger.info("App starting. ENV=%s", settings.ENV)

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(certs_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"status": "ok", "service": app.title}
