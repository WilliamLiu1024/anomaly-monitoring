# AGENTS.md

## Project Overview
This is a Tibet region anomaly monitoring system that detects unusual events such as flag waving, stick/club carrying, and other suspicious activities from video streams. The system processes backend image data and displays results on the frontend with bounding box annotations.

## Technology Stack
- **Backend**: Python FastAPI
- **Frontend**: HTML/CSS/JavaScript (vanilla)
- **Detection**: YOLOv8 (Ultralytics) for object detection
- **Video Processing**: OpenCV
- **ML Framework**: PyTorch

## Build/Lint/Test Commands

### Backend
```bash
# Install dependencies
pip install -r requirements.txt

# Run integrated frontend + backend server
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8001

# Run all tests
pytest tests/ -v

# Run single test
pytest tests/test_api.py::test_health -v
```

### Access Points
- Frontend + Backend: http://localhost:8001
- API Docs: http://localhost:8001/docs

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Root endpoint |
| `/api/health` | GET | Health check |
| `/api/health/detailed` | GET | Detailed health with GPU info |
| `/api/detect` | POST | Image file detection |
| `/api/detect/base64` | POST | Base64 encoded image detection |
| `/api/detect/classes` | GET | Available detection classes |
| `/api/ws/detect` | WebSocket | Real-time stream detection |

## Detection Classes

### Anomaly Classes (High Priority)
| Class | Chinese | Description |
|-------|---------|-------------|
| flag | 旗帜 | Flags, banners |
| stick | 棍棒 | Sticks, clubs |
| club | 棍棒 | Clubs, blunt objects |
| knife | 刀具 | Knives, blades |
| gun | 枪支 | Weapons, guns |
| suspicious_object | 可疑物品 | Unknown suspicious items |

### Standard Classes (COCO Dataset)
Supports 80+ classes including: person, bicycle, car, motorcycle, backpack, umbrella, etc.

## Code Style Guidelines

### Python
- **Imports**: Standard library → third-party → local, alphabetical within groups
- **Formatting**: Black formatter (line length 100), isort for imports
- **Types**: Use type hints for all function signatures
- **Naming**: snake_case for functions/variables, PascalCase for classes
- **Error Handling**: Use custom exception classes, return proper HTTP status codes

### Example Python Code
```python
from typing import List, Optional

from fastapi import APIRouter, File, HTTPException, UploadFile
from PIL import Image

from backend.models.detection import DetectionResult
from backend.services.detector import AnomalyDetector

router = APIRouter()
detector = AnomalyDetector()


@router.post("/detect", response_model=DetectionResult)
async def detect_anomalies(file: UploadFile = File(...)) -> DetectionResult:
    """Detect anomalies in uploaded image."""
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        results = detector.detect(image)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### JavaScript
- **ES6+**: Use const/let, arrow functions, template literals
- **Formatting**: Prettier with default settings
- **Naming**: camelCase for variables/functions, PascalCase for components
- **Async**: Use async/await for API calls

### Example JavaScript
```javascript
class AnomalyMonitor {
    constructor() {
        this.isProcessing = false;
        this.confidenceThreshold = 0.5;
    }

    async detectFrame() {
        const imageData = this.canvas.toDataURL('image/jpeg');
        const response = await fetch('/api/detect/base64', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ image_data: imageData.split(',')[1] }),
        });
        return await response.json();
    }
}
```

### General
- **Error Handling**: Always handle exceptions gracefully, log errors
- **Security**: Validate all inputs, don't expose sensitive data
- **Logging**: Use appropriate log levels (INFO, WARNING, ERROR)

## Project Structure
```
anomaly-monitoring/
├── backend/
│   ├── main.py              # FastAPI app entry
│   ├── api/
│   │   ├── health.py        # Health check endpoints
│   │   ├── detection.py    # Detection endpoints
│   │   └── stream.py        # WebSocket stream endpoints
│   ├── models/
│   │   └── detection.py     # Pydantic models
│   ├── services/
│   │   └── detector.py      # YOLOv8 anomaly detector
│   └── utils/
│       └── image.py         # Image processing utilities
├── frontend/
│   ├── index.html           # Main page
│   ├── css/
│   │   └── style.css       # Dark theme styling
│   └── js/
│       └── app.js          # Frontend application
├── models/                  # YOLO model files (custom models)
├── tests/
│   └── test_api.py         # API tests
├── requirements.txt
├── README.md
└── AGENTS.md
```

## Configuration

### Detector Configuration (backend/services/detector.py)
```python
# Confidence threshold (default: 0.5)
detector = AnomalyDetector(confidence=0.5)

# Custom model path
detector = AnomalyDetector(model_path="models/custom.pt")
```

### Anomaly Classes
Edit `ANOMALY_CLASSES` in `backend/services/detector.py` to customize which classes are flagged as anomalies.

### External Data Directory
- Video files are served from `D:\05Data\anomaly-monitoring\data`
- Frontend video path `videoplayback.mp4` maps to `D:\05Data\anomaly-monitoring\data\videoplayback.mp4`
- `backend/main.py` fails fast on startup if the configured external data directory does not exist

## Testing

### Run Tests
```bash
# All tests
pytest tests/ -v

# Single test file
pytest tests/test_api.py -v

# Single test
pytest tests/test_api.py::test_health -v

# With coverage
pytest tests/ --cov=backend
```

### Test Coverage
- `test_root` - Root endpoint
- `test_health` - Health check
- `test_health_detailed` - Detailed health with GPU info
- `test_get_detection_classes` - Detection classes endpoint
- `test_detect_no_file` - Missing file handling
- `test_detect_invalid_base64` - Invalid input handling

## Important Notes

1. **First Run**: YOLOv8n model (~6MB) will be downloaded automatically on first run
2. **Camera Access**: Browser will prompt for camera permission
3. **Browser Support**: Use Chrome/Edge for best compatibility
4. **GPU Support**: CUDA is auto-detected for faster inference
5. **WebSocket**: Use modern browsers with WebSocket support

## Common Issues

| Issue | Solution |
|-------|----------|
| Camera not working | Check browser permissions |
| Detection slow | Use GPU or reduce frame size |
| Model download fails | Check internet connection |
| CORS errors | Ensure frontend and backend on correct ports |
