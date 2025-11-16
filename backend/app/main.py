"""
FastAPI main application
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from dotenv import load_dotenv
import os

from .database import engine
from . import models

# Load environment variables
load_dotenv()

# Create database tables
models.Base.metadata.create_all(bind=engine)

# Get configuration from environment variables
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
APP_NAME = os.getenv("APP_NAME", "ToDo List API")
API_VERSION = os.getenv("API_VERSION", "v1")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)

# Initialize FastAPI application
app = FastAPI(
    title=APP_NAME,
    description="FastAPI + React ToDo List Application",
    version="1.0.0",
    debug=DEBUG,
    docs_url="/docs" if DEBUG else None,  # Disable docs in production
    redoc_url="/redoc" if DEBUG else None,  # Disable redoc in production
)

# Add rate limiter to app state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ========================================
# Middleware Configuration
# ========================================

# CORS Middleware - Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["*"],
)

# Trusted Host Middleware - Security measure
if not DEBUG:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["*"]  # Configure this properly in production
    )

# ========================================
# Event Handlers
# ========================================

@app.on_event("startup")
async def startup_event():
    """
    Actions to perform on application startup
    """
    print(f"=� {APP_NAME} starting up...")
    print(f"=� Debug mode: {DEBUG}")
    print(f"< CORS Origins: {CORS_ORIGINS}")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Actions to perform on application shutdown
    """
    print(f"=K {APP_NAME} shutting down...")


# ========================================
# Root Endpoints
# ========================================

@app.get("/")
async def root():
    """
    Root endpoint - API information
    """
    return {
        "message": "ToDo List API",
        "version": "1.0.0",
        "docs": "/docs" if DEBUG else "disabled",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring
    """
    return {
        "status": "healthy",
        "service": APP_NAME,
        "version": "1.0.0"
    }


# ========================================
# Router Registration
# ========================================

from .routers import auth, todos, categories

# Authentication router
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])

# Todo router
app.include_router(todos.router, prefix="/api/v1/todos", tags=["Todos"])

# Category router
app.include_router(categories.router, prefix="/api/v1/categories", tags=["Categories"])
