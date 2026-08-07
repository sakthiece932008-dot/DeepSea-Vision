# Quick Start Guide

## 5-Minute Setup

### Prerequisites
- Python 3.9+
- Node.js 16+
- USB camera connected

### Step 1: Clone & Install
```bash
# Clone repo
git clone <repo-url>
cd DeepSea-Vision

# Python setup
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend setup
cd frontend
npm install
```

### Step 2: Configure
```bash
# Copy environment template
cp configs/.env.example configs/.env

# Edit camera settings (if needed)
# CAMERA_DEVICE_ID=0  (default)
```

### Step 3: Run System

**Terminal 1 (Backend)**:
```bash
cd backend
uvicorn main:app --reload
# Runs on http://localhost:8000
```

**Terminal 2 (Frontend)**:
```bash
cd frontend
npm start
# Opens http://localhost:3000
```

### Step 4: Test
- Open `http://localhost:3000` in browser
- You should see live camera feed
- Click on test objects to generate alerts

## Key Features Demo

### 1. Live Video Feed
- Real-time USB camera stream
- Bounding boxes around detected objects
- FPS counter and frame info

### 2. Object Detection
- Automatic detection of fish, mines, torpedoes, etc.
- Confidence scores
- Unique tracking IDs

### 3. Alert System

**Low Risk** (Green):
- No alerts, just logging
- Example: Fish or rocks

**Medium Risk** (Yellow):
- Yellow toast notification
- Log entry in alert history
- Example: Unknown object or unusual movement

**High Risk** (Red):
- Full-screen red modal
- Red flashing border around screen
- Siren audio alert (if volume enabled)
- Requires acknowledgment button
- Example: Mine or torpedo detected with 90%+ confidence

### 4. Dashboard Metrics
- System health (FPS, CPU, Memory)
- Alert timeline chart
- Object statistics
- Alert history log
- Threat level indicator

## Customization

### Change Alert Thresholds
Edit `.env`:
```
ALERT_HIGH_THRESHOLD=0.90
ALERT_MEDIUM_THRESHOLD=0.89
ALERT_LOW_THRESHOLD=0.60
```

### Change Camera Resolution
```
CAMERA_WIDTH=1280
CAMERA_HEIGHT=720
CAMERA_FPS=30
```

### Change Detection Model
```
MODEL_DETECTION=yolov11n  # Options: yolov8n, yolov10n, yolov11s, etc.
```

## Next Steps

1. **Production Deployment**: See `DEPLOYMENT.md`
2. **Advanced Configuration**: See `ARCHITECTURE.md`
3. **API Reference**: See `docs/API.md`
4. **Troubleshooting**: See `DEPLOYMENT.md#troubleshooting`

## File Structure

```
├── agents/              # AI Agents (acquisition → threat)
├── backend/             # FastAPI backend
│   ├── api/            # REST endpoints
│   ├── services/       # Agent pipeline
│   └── websocket/      # Real-time communication
├── frontend/            # React dashboard
│   ├── src/
│   │   ├── components/ # Dashboard components
│   │   ├── hooks/      # WebSocket hook
│   │   └── App.js      # Main app
├── database/            # PostgreSQL schema
├── configs/             # Configuration files
├── logs/                # Application logs
└── requirements.txt     # Python dependencies
```

## Monitoring

### View Logs
```bash
# Backend logs
tail -f logs/backend.log

# Agent logs
tail -f logs/agent_*.log

# Alert logs
tail -f logs/alerts.log
```

### Check API Status
```bash
curl http://localhost:8000/health
curl http://localhost:8000/api/status
curl http://localhost:8000/api/camera-status
```

## Performance Tips

### For CPU-Only Systems
1. Reduce camera resolution to 640×480
2. Use smaller model: `yolov8n`
3. Enable frame skipping: process every 2nd frame
4. Increase max tracking distance for faster association

### For GPU Systems
1. Install CUDA and cuDNN
2. Use larger model: `yolov11m` or `yolov11l`
3. Enable TensorRT optimization
4. Increase batch size for WebRTC encoding

## Troubleshooting

### Camera Not Working?
```bash
# Test camera
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera Error')"

# Try different device ID
# Update CAMERA_DEVICE_ID in .env
```

### WebSocket Connection Failed?
- Ensure backend is running on port 8000
- Check browser console (F12 → Console)
- Verify frontend URL matches in backend `.env`

### No Detections?
- Ensure lighting is adequate
- Test with a video file instead
- Lower confidence threshold (default 0.5)
- Check camera resolution

## Support

- **Issues**: GitHub Issues
- **Documentation**: `/docs`
- **Email**: support@deepsea-vision.dev
