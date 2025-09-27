# Lightweight Python 3.11 base
FROM python:3.11-slim

# Essential environment setup
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app

# Only FFmpeg for video processing
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

# Optimized dependency installation
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application code
COPY . .

# Required directories
RUN mkdir -p uploads outputs

# Expose port and run
EXPOSE 8000
CMD ["python", "run_server.py"]
