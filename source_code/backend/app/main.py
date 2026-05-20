import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base
from app.routers import auth, expenses, analytics, ai_router

_ENV = os.getenv("APP_ENV", "development")
_SECRET = os.getenv("SECRET_KEY", "")
if _ENV == "production" and (not _SECRET or _SECRET == "CHANGE_ME_before_production_use_token_hex_32"):
    raise RuntimeError(
        "SECRET_KEY must be set to a strong random value in production. "
        "Generate with: python -c \"import secrets; print(secrets.token_hex(32))\""
    )


@asynccontextmanager
async def lifespan(application: FastAPI):
    # Import engine here so tests can override DATABASE_URL before this runs
    from app.database import engine
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="CloudSpend AI",
    description="AI-Powered Student Expense Analytics Platform",
    version="1.0.0",
    lifespan=lifespan,
)

_raw_origins = os.getenv("ALLOWED_ORIGINS", "")
allowed_origins = (
    [o.strip() for o in _raw_origins.split(",") if o.strip()]
    if _raw_origins
    else ["http://localhost:3000", "http://127.0.0.1:3000"]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth.router,      prefix="/api/auth",      tags=["Auth"])
app.include_router(expenses.router,  prefix="/api/expenses",  tags=["Expenses"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(ai_router.router, prefix="/api/ai",        tags=["AI"])


@app.get("/")
def root():
    return {"message": "CloudSpend AI API", "version": "1.0.0", "status": "running"}


@app.get("/health")
def health():
    return {"status": "healthy"}
