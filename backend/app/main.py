from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import sys

from app.config import settings
from app.routers import upload, ai

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Spreadsheet Comparer API",
    description="Compare and analyze spreadsheet differences with AI-powered insights",
    version="0.1.0",
)

# Configure CORS for Netlify frontend and local development
allowed_origins = [
    settings.frontend_url,
    "http://localhost:3000",
    "http://localhost:5173",  # Vite dev server default port
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]

if settings.environment == "production":
    allowed_origins = [settings.frontend_url]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    max_age=3600,
)

# Include routers
app.include_router(upload.router)
app.include_router(ai.router)


@app.get("/health")
async def health_check():
    """Health check endpoint for deployment monitoring."""
    return JSONResponse(
        status_code=200,
        content={
            "status": "healthy",
            "environment": settings.environment,
            "message": "Spreadsheet Comparer API is running",
        },
    )


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Spreadsheet Comparer API",
        "docs": "/docs",
        "health": "/health",
    }


@app.on_event("startup")
async def startup_event():
    """Initialize app on startup."""
    logger.info(f"Starting Spreadsheet Comparer API in {settings.environment} mode")
    logger.info(f"Frontend URL: {settings.frontend_url}")
    logger.info(f"Backend URL: {settings.backend_url}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down Spreadsheet Comparer API")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=5555,
        reload=settings.environment == "development",
    )
