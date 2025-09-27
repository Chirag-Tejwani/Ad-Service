from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
import os
import shutil
from datetime import datetime

from app.core.database import get_db
from app.models.project import Project
from app.models.asset import Asset
from app.models.render_job import RenderJob
from app.schemas import ProjectCreate, ProjectResponse, AssetResponse, RenderJobResponse
from app.services.rabbitmq_service import RabbitMQService

router = APIRouter(prefix="/projects", tags=["Projects"])

@router.post(
    "/", 
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new project",
    description="Create a new project with title and optional description"
)
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """
    Create a new project for organizing ads and assets.
    
    - **title**: Project title (required)
    - **description**: Optional project description
    """
    db_project = Project(
        title=project.title,
        description=project.description
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@router.post(
    "/{project_id}/assets", 
    response_model=AssetResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload an asset",
    description="Upload an image (JPEG, PNG) or video (MP4) file to a project"
)
def upload_asset(
    project_id: int, 
    file: UploadFile = File(..., description="Image (JPEG, PNG) or video (MP4) file to upload"), 
    db: Session = Depends(get_db)
):
    """
    Upload an asset (image or video) to a project.
    
    Supported file types:
    - Images: JPEG, PNG
    - Videos: MP4
    """
    # Check if project exists
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Validate file type - only JPEG, PNG, and MP4
    allowed_types = {
        'image/jpeg', 'image/jpg', 'image/png',
        'video/mp4'
    }
    
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported file type: {file.content_type}. Only JPEG, PNG images and MP4 videos are allowed."
        )
    
    # Create uploads directory if it doesn't exist
    upload_dir = f"uploads/project_{project_id}"
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{file.filename}"
    file_path = os.path.join(upload_dir, filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Determine file type category
    file_type = "unknown"
    if file.content_type:
        if file.content_type.startswith("image/"):
            file_type = "image"
        elif file.content_type.startswith("video/"):
            file_type = "video"
    
    # Get file size
    file_size = os.path.getsize(file_path)
    
    # Save asset to database
    asset = Asset(
        filename=file.filename,
        file_path=file_path,
        file_type=file_type,
        file_size=file_size,
        project_id=project_id
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    
    return asset

@router.post(
    "/{project_id}/render", 
    response_model=RenderJobResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Enqueue a render job",
    description="Start a background video rendering job for the project"
)
def enqueue_render_job(project_id: int, db: Session = Depends(get_db)):
    """
    Enqueue a video rendering job for the project.
    
    This will:
    1. Create a render job record
    2. Publish the job to RabbitMQ queue
    3. Return the job ID for status tracking
    """
    # Check if project exists
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Check if project has assets
    assets = db.query(Asset).filter(Asset.project_id == project_id).all()
    if not assets:
        raise HTTPException(
            status_code=400, 
            detail="Project has no assets to render. Upload some assets first."
        )
    
    # Create render job
    render_job = RenderJob(project_id=project_id)
    db.add(render_job)
    db.commit()
    db.refresh(render_job)
    
    # Publish job to RabbitMQ
    try:
        rabbitmq_service = RabbitMQService()
        success = rabbitmq_service.publish_render_job(render_job.id)
        rabbitmq_service.close()
        
        if not success:
            raise HTTPException(
                status_code=500,
                detail="Failed to enqueue render job. Please try again."
            )
    except Exception as e:
        # Update job status to failed
        render_job.status = "failed"
        render_job.error_message = f"Failed to enqueue job: {str(e)}"
        db.commit()
        
        raise HTTPException(
            status_code=500,
            detail=f"Failed to enqueue render job: {str(e)}"
        )
    
    return render_job
