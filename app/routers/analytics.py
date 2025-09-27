from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import json

from app.core.database import get_db
from app.models.analytics import Analytics
from app.models.project import Project
from app.schemas import AnalyticsEvent, AnalyticsResponse

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.post(
    "/", 
    response_model=AnalyticsResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Log analytics event",
    description="Log an analytics event for a project (play, click, impression, etc.)"
)
def log_analytics_event(
    event: AnalyticsEvent,
    db: Session = Depends(get_db)
):
    """
    Log an analytics event for tracking user interactions.
    
    - **project_id**: ID of the project
    - **event_type**: Type of event (play, click, impression, etc.)
    - **event_data**: Optional additional data as JSON
    """
    # Check if project exists
    project = db.query(Project).filter(Project.id == event.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Convert event_data to JSON string if provided
    event_data_json = None
    if event.event_data:
        event_data_json = json.dumps(event.event_data)
    
    # Create analytics record
    analytics_event = Analytics(
        project_id=event.project_id,
        event_type=event.event_type,
        event_data=event_data_json
    )
    
    db.add(analytics_event)
    db.commit()
    db.refresh(analytics_event)
    
    return analytics_event
