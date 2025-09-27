from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.database import engine, Base, init_db
from app.routers import projects, jobs, analytics
# Import all models to ensure they're registered
from app.models import Project, Asset, RenderJob, Analytics
import os

# Initialize database
init_db()

# Create necessary directories
os.makedirs("uploads", exist_ok=True)
os.makedirs("outputs", exist_ok=True)

app = FastAPI(
    title="Ad Service API",
    description="""
    ## SaaS Platform for Creating and Rendering Playable Ads
    
    ### Core Endpoints:
    1. **POST /projects** - Create a new project
    2. **POST /projects/{id}/assets** - Upload an asset (image/video)
    3. **POST /projects/{id}/render** - Enqueue a render job
    4. **GET /jobs/{id}** - Check job status
    5. **POST /analytics** - Log analytics event
    
    ### Features:
    - Project Management
    - Asset Upload (JPEG, PNG, MP4)
    - RabbitMQ Job Queue
    - FFmpeg Video Rendering
    - Analytics Logging
    """,
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(projects.router)
app.include_router(jobs.router)
app.include_router(analytics.router)

@app.get("/", tags=["Root"])
def read_root():
    """
    Root endpoint - API health check
    """
    return {
        "message": "Ad Service API",
        "version": "1.0.0",
        "endpoints": [
            "POST /projects - Create project",
            "POST /projects/{id}/assets - Upload asset", 
            "POST /projects/{id}/render - Enqueue render job",
            "GET /jobs/{id} - Check job status",
            "POST /analytics - Log analytics event"
        ],
        "docs": "/docs"
    }

@app.get("/health", tags=["Health"])
def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "database": "connected",
        "queue": "rabbitmq"
    }

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc)
        }
    )
