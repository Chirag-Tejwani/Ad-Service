#!/usr/bin/env python3
"""
Database initialization script
"""
import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base

# Add the app directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import all models to ensure they're registered with SQLAlchemy
from app.models import Project, Asset, RenderJob
from app.core.database import Base

def init_database():
    """Initialize the database with all tables"""
    print("🗄️  Initializing Ad Service Database...")
    
    # Use relative path and ensure directory exists
    db_path = "ad_service.db"
    print(f"📁 Database path: {os.path.abspath(db_path)}")
    
    # Create engine with relative path
    engine = create_engine(f"sqlite:///{db_path}", echo=False)
    
    # Create all tables using the Base from database.py
    Base.metadata.create_all(bind=engine)
    
    print("✅ Database initialized successfully!")
    print("📊 Tables created:")
    print("   - projects")
    print("   - assets") 
    print("   - render_jobs")
    
    return True

if __name__ == "__main__":
    try:
        init_database()
        print("\n🎉 Database setup complete!")
        print("🚀 You can now run: python3 run_server.py")
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
