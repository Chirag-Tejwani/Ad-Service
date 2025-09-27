from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, func, Text
from sqlalchemy.orm import relationship
from app.core.database import Base
from enum import Enum

class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"

class RenderJob(Base):
    __tablename__ = "render_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    status = Column(String(20), nullable=False, default=JobStatus.PENDING)
    output_path = Column(String(500))  # Path to rendered video
    error_message = Column(Text)  # Error details if failed
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    
    # Relationships
    project = relationship("Project", back_populates="render_jobs")
