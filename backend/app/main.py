import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import connect_to_mongo, close_mongo_connection
from app.routes import auth, predict, market
from app.utils.rate_limiter import rate_limit_dependency

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize MongoDB connection
    await connect_to_mongo()
    yield
    # Shutdown: Close database connections
    await close_mongo_connection()

app = FastAPI(
    title="AgriVision AI API",
    description="Backend API supporting Crop Disease Diagnosis and Mandi Market Intelligence",
    version="1.0.0",
    lifespan=lifespan,
    dependencies=[Depends(rate_limit_dependency)]
)

# Enable CORS for React frontend requests
origins = [org.strip() for org in settings.CORS_ORIGINS.split(",") if org.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure local static uploads directory exists
static_uploads_path = os.path.join(os.path.dirname(__file__), "..", "static")
os.makedirs(os.path.join(static_uploads_path, "uploads"), exist_ok=True)

# Mount static folder to serve uploaded files locally if Cloudinary is unused
app.mount("/static", StaticFiles(directory=static_uploads_path), name="static")

# Register Routers
app.include_router(auth.router, prefix="/api")
app.include_router(predict.router, prefix="/api")
app.include_router(market.router, prefix="/api")

@app.get("/")
def read_root():
    return {
        "app": "AgriVision AI",
        "status": "Healthy",
        "version": "1.0.0",
        "docs_url": "/docs"
    }
