#!/usr/bin/env python3
"""
Run RabbitMQ consumer for render jobs
"""
import sys
import os

# Add app to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.rabbitmq_service import RabbitMQService

if __name__ == "__main__":
    print("🚀 Starting RabbitMQ Consumer")
    print("=" * 50)
    print("Architecture: FastAPI → RabbitMQ → FFmpeg Processing")
    print("=" * 50)
    
    try:
        consumer = RabbitMQService()
        consumer.start_consuming()
    except KeyboardInterrupt:
        print("\n🛑 Consumer stopped")
    except Exception as e:
        print(f"❌ Consumer error: {e}")
        sys.exit(1)
