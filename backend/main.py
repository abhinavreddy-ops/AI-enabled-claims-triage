"""
AI-Enabled Claims Triage — Backend API
FastAPI application entrypoint.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from routers import health, claims, dashboard
from services import claims_service


# ---------- Lifespan: load data on startup ----------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load claims data into memory on startup."""
    print("🚀 Starting Claims Triage Backend API...")
    claims_service.load_claims()
    yield
    print("👋 Shutting down Claims Triage Backend API...")


# ---------- App ----------

app = FastAPI(
    title="AI Claims Triage API",
    description="Backend API for the AI-Enabled Claims Triage and Settlement Support System",
    version="1.0.0",
    lifespan=lifespan,
)


# ---------- CORS ----------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",    # React dev server (CRA)
        "http://localhost:5173",    # Vite dev server
        "http://localhost:5174",    # Vite alt port
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "*",                        # Allow all during hackathon dev
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Global Exception Handler ----------

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch unhandled exceptions — never expose stack traces."""
    print(f"❌ Unhandled error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please try again later."},
    )


# ---------- Routers ----------

app.include_router(health.router, prefix="/api")
app.include_router(claims.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")


# ---------- Root ----------

@app.get("/", tags=["Root"])
async def root():
    return {
        "service": "AI Claims Triage API",
        "docs": "/docs",
        "health": "/api/health",
    }
