# Media Service

A dedicated microservice for media processing, text-to-speech generation, and AI-powered text improvement.

## 🚀 Features

### Text Processing
- **Text Improvement**: AI-powered translation improvement for naturalness and accuracy
- **Content Summarization**: Generate comprehensive summaries using AI
- **Content Moderation**: Check content appropriateness using AI
- **Chunked Processing**: Handle long texts efficiently

### Audio Generation
- **Text-to-Speech**: Generate high-quality audio using Google Cloud TTS
- **Multi-language Support**: 16 supported languages with Neural2 voices
- **Voice Types**: Neural2 and Standard voice options
- **Batch Processing**: Generate multiple audio files efficiently

### Media Processing
- **Image Processing**: Resize, compress, watermark, and enhance images
- **Video Processing**: Basic video operations (placeholder for future implementation)
- **File Upload**: Direct file upload to cloud storage
- **Format Conversion**: Convert between different media formats

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Content API   │    │  Media Service  │    │  Cloud Storage  │
│                 │    │                 │    │                 │
│ - CRUD          │◄──►│ - Text Process  │◄──►│ - Audio Files   │
│ - Search        │    │ - Audio Gen     │    │ - Images        │
│ - Likes         │    │ - Media Process │    │ - Videos        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 API Endpoints

### Text Processing (`/text`)
- `POST /text/improve` - Improve translated text
- `POST /text/summarize` - Generate content summary
- `POST /text/check-appropriateness` - Check content appropriateness
- `POST /text/improve-chunked` - Improve long text in chunks

### Audio Generation (`/audio`)
- `POST /audio/generate` - Generate audio from text
- `GET /audio/{audio_id}` - Get audio information
- `DELETE /audio/{audio_id}` - Delete audio file
- `POST /audio/batch-generate` - Generate multiple audio files

### Media Processing (`/media`)
- `POST /media/process` - Process media files
- `POST /media/upload` - Upload media file
- `POST /media/process-image` - Process uploaded image
- `POST /media/process-video` - Process uploaded video
- `DELETE /media/{file_id}` - Delete processed file

## 🛠️ Setup

### Prerequisites
- Python 3.11+
- Google Cloud credentials
- OpenAI API key (optional)

### Installation

1. **Clone and navigate to media service**
```bash
cd media-service
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set environment variables**
```bash
export GOOGLE_APPLICATION_CREDENTIALS="path/to/your/credentials.json"
export GCS_BUCKET="your-bucket-name"
export OPENAI_API_KEY="your-openai-api-key"  # Optional
```

5. **Run the service**
```bash
uvicorn main:app --host 0.0.0.0 --port 8081 --reload
```

## 🔧 Configuration

### Environment Variables
- `GOOGLE_APPLICATION_CREDENTIALS`: Path to Google Cloud service account key
- `GCS_BUCKET`: Google Cloud Storage bucket name
- `OPENAI_API_KEY`: OpenAI API key for text processing (optional)

### Supported Languages
- English (en)
- Hindi (hi)
- Bengali (bn)
- Marathi (mr)
- Telugu (te)
- Tamil (ta)
- Gujarati (gu)
- Urdu (ur)
- Kannada (kn)
- Odia (or)
- Malayalam (ml)
- Punjabi (pa)
- French (fr)
- Spanish (es)
- German (de)
- Chinese (zh)

## 📝 Usage Examples

### Text Improvement
```bash
curl -X POST "http://localhost:8081/text/improve" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "This is a sample text for improvement",
    "target_language": "en",
    "content_type": "general"
  }'
```

### Audio Generation
```bash
curl -X POST "http://localhost:8081/audio/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello, this is a test audio generation",
    "language": "en",
    "voice_type": "neural2"
  }'
```

### Image Processing
```bash
curl -X POST "http://localhost:8081/media/process-image" \
  -F "file=@image.jpg" \
  -F "operations=resize,compress,watermark"
```

## 🔗 Integration with Content Service

### Synchronous Integration
```python
import httpx

async def create_content_with_media(content_data):
    # Create content first
    content_response = await content_service.create_content(content_data)
    
    # Call media service for processing
    async with httpx.AsyncClient() as client:
        # Generate summary
        summary_response = await client.post(
            "http://localhost:8081/text/summarize",
            json={"content": content_data["body"], "language": content_data["language"]}
        )
        
        # Generate audio
        audio_response = await client.post(
            "http://localhost:8081/audio/generate",
            json={"text": summary_response.json()["summary"], "language": content_data["language"]}
        )
    
    # Update content with media URLs
    await content_service.update_content(content_response["id"], {
        "summary": summary_response.json()["summary"],
        "audio_url": audio_response.json()["audio_url"]
    })
```

### Asynchronous Integration (Recommended)
```python
# Content service publishes events
async def create_content(content_data):
    content_id = await content_service.create_content(content_data)
    
    # Publish media processing event
    await event_bus.publish("content.created", {
        "content_id": content_id,
        "text": content_data["body"],
        "language": content_data["language"]
    })
    
    return content_id

# Media service subscribes to events
@event_handler("content.created")
async def process_content_media(event_data):
    # Process media asynchronously
    summary = await text_processor.summarize_content(event_data["text"], event_data["language"])
    audio_url = await audio_processor.generate_audio(summary, event_data["language"])
    
    # Update content via API call
    await content_service.update_content(event_data["content_id"], {
        "summary": summary,
        "audio_url": audio_url
    })
```

## 🧪 Testing

### Run tests
```bash
pytest tests/
```

### Health check
```bash
curl http://localhost:8081/health
```

## 📊 Monitoring

### Health Endpoints
- `GET /health` - Service health status
- `GET /docs` - API documentation (Swagger UI)
- `GET /redoc` - Alternative API documentation

### Logging
The service includes comprehensive logging for:
- API requests and responses
- Media processing operations
- Error handling and debugging
- Performance metrics

## 🔒 Security

- **Authentication**: Integrate with your existing auth system
- **Rate Limiting**: Implement rate limiting for API endpoints
- **Input Validation**: All inputs are validated using Pydantic models
- **Error Handling**: Comprehensive error handling with appropriate HTTP status codes

## 🚀 Deployment

### Docker
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8081

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8081"]
```

### Kubernetes
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: media-service
spec:
  replicas: 3
  selector:
    matchLabels:
      app: media-service
  template:
    metadata:
      labels:
        app: media-service
    spec:
      containers:
      - name: media-service
        image: media-service:latest
        ports:
        - containerPort: 8081
        env:
        - name: GCS_BUCKET
          value: "your-bucket-name"
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License. 