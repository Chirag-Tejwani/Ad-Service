from sqlalchemy import Column, Integer, String, DateTime, func, Text
from app.core.database import Base

class Analytics(Base):
    __tablename__ = "analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, nullable=False, index=True)
    event_type = Column(String(50), nullable=False, index=True)
    event_data = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
