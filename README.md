# Ad Service Backend

A FastAPI-based backend for a SaaS platform that allows users to create and render playable ads.

## 🎯 **Core Endpoints**

1. **POST /projects** - Create a new project (title, description)
2. **POST /projects/{id}/assets** - Upload an asset (image/video)
3. **POST /projects/{id}/render** - Enqueue a render job
4. **GET /jobs/{id}** - Check job status (pending, processing, done, failed)
5. **POST /analytics** - Log analytics event (projectId, eventType)

## 🚀 **Quick Start**

### **Install Dependencies**
```bash
pip install -r requirements.txt
```

### **Start RabbitMQ**
```bash
brew services start rabbitmq
```

### **Run the Application**
```bash
# Terminal 1: FastAPI server
python3 run_server.py

# Terminal 2: RabbitMQ consumer
python3 run_rabbitmq_consumer.py
```

## 📡 **API Usage**

### **1. Create Project**
```bash
curl -X POST "http://localhost:8000/projects/" \
  -H "Content-Type: application/json" \
  -d '{"title": "My Project", "description": "Test project"}'
```

### **2. Upload Asset**
```bash
curl -X POST "http://localhost:8000/projects/1/assets" \
  -F "file=@image.jpg"
```

### **3. Start Render Job**
```bash
curl -X POST "http://localhost:8000/projects/1/render"
```

### **4. Check Job Status**
```bash
curl "http://localhost:8000/jobs/1"
```

### **5. Log Analytics Event**
```bash
curl -X POST "http://localhost:8000/analytics/" \
  -H "Content-Type: application/json" \
  -d '{"project_id": 1, "event_type": "play"}'
```

## 📊 **Database Schema**

### **Projects Table**
- `id` (Primary Key)
- `title` (String)
- `description` (Text)
- `created_at` (DateTime)
- `updated_at` (DateTime)

### **Assets Table**
- `id` (Primary Key)
- `filename` (String)
- `file_path` (String)
- `file_type` (String: image, video)
- `file_size` (Integer)
- `project_id` (Foreign Key)
- `created_at` (DateTime)

### **Render Jobs Table**
- `id` (Primary Key)
- `status` (String: pending, processing, done, failed)
- `output_path` (String)
- `error_message` (Text)
- `project_id` (Foreign Key)
- `created_at` (DateTime)
- `started_at` (DateTime)
- `completed_at` (DateTime)

### **Analytics Table**
- `id` (Primary Key)
- `project_id` (Foreign Key)
- `event_type` (String: play, click, impression, etc.)
- `event_data` (Text: JSON)
- `created_at` (DateTime)

## 🎬 **Supported File Types**

- **Images**: JPEG, PNG
- **Videos**: MP4

## 📚 **API Documentation**

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🏗️ **Architecture**

```
FastAPI → RabbitMQ → FFmpeg Processing
```

- **FastAPI** - REST API server
- **RabbitMQ** - Message broker for job queue
- **SQLite** - Database for projects, assets, jobs, analytics
- **FFmpeg** - Video processing engine
