from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
from app.models.render_job import JobStatus

# Project schemas
class ProjectCreate(BaseModel):
    title: str
    description: Optional[str] = None

class ProjectResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

# Asset schemas
class AssetResponse(BaseModel):
    id: int
    filename: str
    file_path: str
    file_type: str
    file_size: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True

# Render Job schemas
class RenderJobResponse(BaseModel):
    id: int
    status: JobStatus
    output_path: Optional[str]
    error_message: Optional[str]
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True

# Analytics schemas
class AnalyticsEvent(BaseModel):
    project_id: int
    event_type: str
    event_data: Optional[Dict[str, Any]] = None

class AnalyticsResponse(BaseModel):
    id: int
    project_id: int
    event_type: str
    event_data: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True
