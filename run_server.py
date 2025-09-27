import uvicorn
import os
from app.core.database import init_db

# Initialize database before starting server
print("Initializing database...")
init_db()

if __name__ == "__main__":
    print("Starting Ad Service API server...")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
