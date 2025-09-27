from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.render_job import RenderJob
from app.schemas import RenderJobResponse

router = APIRouter(prefix="/jobs", tags=["Render Jobs"])

@router.get(
    "/{job_id}", 
    response_model=RenderJobResponse,
    summary="Get job status",
    description="Check the current status of a render job"
)
def get_job_status(job_id: int, db: Session = Depends(get_db)):
    """
    Get the current status of a render job.
    
    Possible statuses:
    - **pending**: Job is queued but not started
    - **processing**: Job is currently being processed
    - **done**: Job completed successfully
    - **failed**: Job failed with an error
    """
    render_job = db.query(RenderJob).filter(RenderJob.id == job_id).first()
    if not render_job:
        raise HTTPException(status_code=404, detail="Render job not found")
    
    return render_job
