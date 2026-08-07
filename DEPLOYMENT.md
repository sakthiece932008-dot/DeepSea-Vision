# DeepSea Vision - Installation & Deployment Guide

## System Requirements

- **Python**: 3.9+
- **Node.js**: 16+
- **PostgreSQL**: 12+ (optional for production, can use SQLite for dev)
- **OS**: Linux/Windows/macOS
- **Camera**: USB camera or USB video device
- **Storage**: ~2GB for models and dependencies

## Architecture Overview

```
┌─────────────────────┐
│   USB Camera Input   │
└──────────┬──────────┘
           │
      ┌────▼─────────────────────────────┐
      │  Agent 1: Data Acquisition       │ (Capture frames, FPS tracking)
      └────┬────────────────────────────┘
           │
      ┌────▼──────────────────────────┐
      │  Agent 2: Image Enhancement   │ (Denoise, CLAHE, unsharp)
      └────┬────────────────────────┘
           │
      ┌────▼──────────────────────────┐
      │  Agent 3: Object Detection     │ (YOLO-small, RT-DETR)
      └────┬────────────────────────┘
           │
      ┌────▼────────────────────────────┐
      │  Agent 4: Multi-Object Tracking  │ (OCSORT, trajectory)
      └────┬───────────────────────────┘
           │
      ┌────▼──────────────────────────┐
      │  Agent 5: Scene Understanding  │ (Anomalies, crowds)
      └────┬────────────────────────┘
           │
      ┌────▼──────────────────────────┐
      │  Agent 6: Threat Assessment    │ (Risk scoring)
      └────┬────────────────────────┘
           │
      ┌────▼────────────────────────────────┐
      │  FastAPI Backend + WebSocket Server  │
      └────┬────────────────────────────────┘
           │
      ┌────▼──────────────────────────┐
      │  React Dashboard               │ (Live video + alerts)
      └───────────────────────────────┘
```

## Installation

### 1. Clone Repository
```bash
git clone https://github.com/sakthiece932008-dot/DeepSea-Vision.git
cd DeepSea-Vision
```

### 2. Backend Setup

#### Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### Install Dependencies
```bash
pip install -r requirements.txt
```

#### Configure Environment
```bash
cp configs/.env.example configs/.env
```

Edit `configs/.env`:
```
CAMERA_DEVICE_ID=0
CAMERA_WIDTH=1280
CAMERA_HEIGHT=720
CAMERA_FPS=30
MODEL_DETECTION=yolov11n
CONFIDENCE_THRESHOLD=0.5
ALERT_HIGH_THRESHOLD=0.90
ALERT_MEDIUM_THRESHOLD=0.89
ALERT_LOW_THRESHOLD=0.60
API_HOST=0.0.0.0
API_PORT=8000
FRONTEND_URL=http://localhost:3000
```

#### Setup Database (PostgreSQL)
```bash
# Create database
createdb deepsea_vision

# Apply schema
psql deepsea_vision < database/schema.sql

# Update .env with DB credentials
DB_HOST=localhost
DB_USER=postgres
DB_PASSWORD=your_password
DB_NAME=deepsea_vision
```

**For Development (SQLite):** Skip DB setup; models use in-memory storage.

#### Start Backend
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at `http://localhost:8000`  
API docs: `http://localhost:8000/docs`

### 3. Frontend Setup

#### Install Dependencies
```bash
cd frontend
npm install
```

#### Start Development Server
```bash
npm start
```

Frontend will open at `http://localhost:3000`

## Usage

### Running the System

1. **Start Backend** (Terminal 1):
   ```bash
   uvicorn backend.main:app --reload
   ```

2. **Start Frontend** (Terminal 2):
   ```bash
   cd frontend
   npm start
   ```

3. **Open Dashboard**: Navigate to `http://localhost:3000`

### Dashboard Features

- **Live Video Feed**: Real-time camera stream with bounding boxes
- **Object Detection**: Lists all detected objects with tracking IDs
- **Threat Level Indicator**: Shows overall system threat status
- **Alert Timeline**: Chart of high/medium-risk alerts over time
- **System Health**: FPS, CPU, memory metrics
- **Alert History**: Recent alerts with details

### Alert System

#### Low Risk (Green)
- Fish, coral, rocks
- Confidence < 60%
- No notification

#### Medium Risk (Yellow)
- Unknown objects or suspicious movement
- Confidence 60–89%
- Toast notification + log entry
- No siren

#### High Risk (Red)
- Mines, torpedoes, or high-confidence hazards
- Confidence ≥ 90%
- Full-screen modal overlay
- Red flashing border + siren audio
- Requires operator acknowledgment

## Configuration

### Agent Configuration

Edit `configs/agent_config.yaml` (optional):
```yaml
acquisition:
  camera_device: 0
  fps: 30
  resolution: [1280, 720]

detection:
  model: yolov11n
  confidence_threshold: 0.5

tracking:
  max_tracking_distance: 50
  max_age_frames: 30

threat:
  high_risk_threshold: 0.90
  medium_risk_threshold: 0.89
```

### Alert Configuration

Edit `configs/alert_config.yaml` (optional):
```yaml
high_risk_classes:
  - mine
  - torpedo

medium_risk_classes:
  - underwater_vehicle
  - unknown

thresholds:
  high: 0.90
  medium: 0.89
  low: 0.60
```

## Logging

Logs are stored in `logs/` directory:
- `agent_acquisition.log`
- `agent_detection.log`
- `agent_tracking.log`
- `backend.log`
- `alerts.log`

Configure log level in `.env`: `LOG_LEVEL=INFO|DEBUG|WARNING|ERROR`

## Model Weights

Download YOLO model weights (first run):
```bash
python -c "from ultralytics import YOLO; YOLO('yolov11n.pt')"
```

Models are cached in `~/.cache/torch/` or `weights/` directory.

## Troubleshooting

### Camera Not Found
```bash
# List available cameras
python -c "import cv2; cap = cv2.VideoCapture(0); print(cap.get(cv2.CAP_PROP_FRAME_WIDTH))"
```

Update `CAMERA_DEVICE_ID` in `.env` if camera index differs.

### WebSocket Connection Failed
- Check frontend URL in `.env`
- Ensure backend is running
- Check browser console for errors

### Model Download Issues
```bash
# Force model download
pip install --upgrade ultralytics
python -c "from ultralytics import YOLO; YOLO('yolov11n.pt', force=True)"
```

### High Latency / Low FPS
- Reduce camera resolution: `CAMERA_WIDTH=640, CAMERA_HEIGHT=480`
- Use smaller model: `yolov8n.pt` instead of `yolov11n.pt`
- Enable GPU acceleration (install CUDA/ONNX Runtime)

## Performance Tuning (CPU-Only)

1. **Use ONNX Runtime** (faster inference):
   ```bash
   pip install onnxruntime
   ```

2. **Quantize Model** (reduce size):
   ```python
   from ultralytics import YOLO
   model = YOLO('yolov11n.pt')
   model.export(format='onnx', half=True)
   ```

3. **Batch Processing**: Group frames for better throughput

4. **Reduce Detection Frequency**: Run detection every Nth frame

## Docker Deployment (Optional)

### Build Image
```bash
docker build -t deepsea-vision .
```

### Run Container
```bash
docker run -it \
  --device /dev/video0 \
  -p 8000:8000 \
  -p 3000:3000 \
  -e CAMERA_DEVICE_ID=0 \
  deepsea-vision
```

## Production Deployment

### Recommendations

1. **Use NVIDIA GPU** for real-time performance
2. **Deploy with Gunicorn** (FastAPI):
   ```bash
   gunicorn backend.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

3. **Use Nginx** as reverse proxy
4. **Enable SSL/TLS** for secure WebSocket (wss://)
5. **Use PostgreSQL** for persistent storage
6. **Setup Redis** for caching and pub/sub
7. **Implement RabbitMQ** for message queuing

### Example nginx.conf
```nginx
server {
    listen 443 ssl http2;
    server_name deepsea-vision.example.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location /api {
        proxy_pass http://backend:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    location / {
        proxy_pass http://frontend:3000;
    }
}
```

## API Reference

### REST Endpoints

#### Get Status
```
GET /api/status
Response: { "is_running": true, "agents": {...} }
```

#### Get Camera Status
```
GET /api/camera-status
Response: { "is_open": true, "fps": 29.5, "resolution": "1280x720" }
```

#### Get Alert History
```
GET /api/alert-history?limit=50
Response: { "alerts": [...], "total": 45 }
```

### WebSocket Endpoint

```
ws://localhost:8000/api/ws
```

**Message Format (Server → Client)**:
```json
{
  "type": "frame_update",
  "data": {
    "frame_id": 123,
    "timestamp": "2026-08-07T10:02:10Z",
    "fps": 29.5,
    "tracked_objects": [...],
    "alerts": [...],
    "threat_level": {...}
  }
}
```

## Future Enhancements

- [ ] Multi-camera support
- [ ] Sonar data fusion
- [ ] 3D underwater mapping
- [ ] Autonomous ROV integration
- [ ] Historical playback & analytics
- [ ] AI-generated incident reports
- [ ] Operator activity logging
- [ ] Advanced anomaly detection (unsupervised learning)
- [ ] Real-time model fine-tuning
- [ ] Hardware acceleration (ONNX, TensorRT)

## Contributing

1. Create a feature branch: `git checkout -b feature/my-feature`
2. Commit changes: `git commit -am 'Add feature'`
3. Push to branch: `git push origin feature/my-feature`
4. Submit pull request

## License

MIT License - See LICENSE file

## Support

- **Documentation**: See `docs/` folder
- **Issues**: GitHub Issues
- **Email**: support@deepsea-vision.dev

---

**Built for underwater surveillance with AI-powered threat intelligence.**
