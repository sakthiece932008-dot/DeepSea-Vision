# DeepSea Vision - System Architecture

## Overview

DeepSea Vision is a **production-grade multi-agentic underwater AI surveillance system** designed for real-time threat detection, object tracking, and intelligent alerting. The system processes live USB camera feeds through a pipeline of 6 specialized agents, each responsible for a specific function.

## Agent Pipeline Architecture

### 1. Data Acquisition Agent
**Responsibility**: Capture and timestamp frames from USB camera

```python
Input: USB Camera (device_id=0)
Output: Raw frame bytes + metadata
```

**Features**:
- USB camera capture via OpenCV
- Frame timestamping (UTC)
- FPS tracking and monitoring
- Configurable resolution and FPS
- Frame skipping for performance tuning

**Tech Stack**: OpenCV, Python threading

**Performance Metrics**:
- Latency: ~5-10ms per frame
- Memory: ~50MB for frame buffering
- CPU: Low (hardware-accelerated capture)

---

### 2. Image Enhancement Agent
**Responsibility**: Improve image quality for better detection

```python
Input: Raw frame
Processing: Denoise → CLAHE → Unsharp Mask
Output: Enhanced frame
```

**Enhancements Applied**:
1. **Denoising** (`cv2.fastNlMeansDenoisingColored`)
   - Reduces noise artifacts
   - Improves low-light visibility

2. **CLAHE** (Contrast Limited Adaptive Histogram Equalization)
   - Enhances local contrast
   - Improves underwater visibility

3. **Unsharp Masking**
   - Sharpens edges
   - Improves object definition

**Tech Stack**: OpenCV, NumPy

**Performance Metrics**:
- Latency: ~15-30ms per frame
- Memory: ~100MB (frame processing buffers)
- CPU: Medium (multi-threaded)

---

### 3. Object Detection Agent
**Responsibility**: Detect underwater objects with classification

```python
Input: Enhanced frame
Model: YOLO v11n (640×640 input)
Output: Detections with bboxes, confidence, class
```

**Detectable Classes**:
- `fish` (low risk)
- `coral` (low risk)
- `rock` (low risk)
- `underwater_vehicle` (medium risk)
- `mine` (high risk)
- `torpedo` (high risk)
- `pipeline` (low risk)
- `unknown` (medium risk)

**Model Specifications**:
- Architecture: YOLOv11n (nano, lightweight)
- Input size: 640×640
- Inference backend: ONNX (CPU) or PyTorch (GPU)
- Confidence threshold: 0.5 (configurable)
- NMS threshold: 0.45

**Tech Stack**: Ultralytics YOLO, PyTorch/ONNX Runtime

**Performance Metrics**:
- Latency: ~100-200ms per frame (CPU only)
- Model size: ~13MB
- Memory: ~200MB during inference
- CPU: High (model inference bottleneck)

---

### 4. Multi-Object Tracking Agent
**Responsibility**: Track objects across frames, calculate trajectory & speed

```python
Input: Detections from Agent 3
Tracking Algorithm: Centroid Distance (simplified)
Output: Tracked objects with IDs, trajectory, speed, direction
```

**Tracking Features**:
- Centroid-based association
- Euclidean distance metric
- Exponential weighted moving average (speed smoothing)
- Trajectory history (last 30 frames)
- Direction estimation (8-directional compass)

**Object Lifecycle**:
1. **New Detection**: Centroid distance < max_tracking_distance (50px)
2. **Update**: Add to trajectory, calculate speed
3. **Aging**: Track objects for up to 30 frames without detection
4. **Pruning**: Remove tracks older than max_age_frames

**Tech Stack**: NumPy, Python collections

**Performance Metrics**:
- Latency: ~10-20ms per frame
- Memory: ~50-100MB (per 100 tracked objects)
- CPU: Low (lightweight distance calculations)

---

### 5. Scene Understanding Agent
**Responsibility**: Analyze scene for anomalies and patterns

```python
Input: Tracked objects + detections
Analysis: Crowds, anomalies, entry/exit events
Output: Scene analysis report
```

**Anomaly Detection**:
1. **Crowd Detection**
   - Triggers if total_objects > crowd_threshold (default: 10)
   - Severity: low if <20, medium if ≥20

2. **Unusual Movement**
   - Detects rapid movement (speed > 15 px/frame)
   - Flags objects moving abnormally fast

3. **Entry/Exit Events**
   - Tracks object count changes
   - Reports new objects entering
   - Reports object disappearances

**Tech Stack**: NumPy, Python collections

**Performance Metrics**:
- Latency: ~5-10ms per frame
- Memory: ~30MB
- CPU: Low

---

### 6. Threat Assessment Agent
**Responsibility**: Assign risk scores and generate alerts

```python
Input: Tracked objects + scene analysis
Scoring: Confidence × Class Risk × Behavior
Output: Alerts with risk level (low/medium/high)
```

**Risk Scoring Logic**:

| Class | Confidence | Risk Level |
|-------|-----------|-----------|
| mine, torpedo | ≥90% | **HIGH** |
| unknown | ≥70% | **MEDIUM** |
| underwater_vehicle | ≥89% | **MEDIUM** |
| fish, coral, rock | Any | **LOW** |
| Any | 60–89% | **MEDIUM** |
| Any | <60% | **LOW** |

**Alert Actions**:

| Risk Level | Action | Duration |
|-----------|--------|----------|
| Low | Log only | Persistent |
| Medium | Yellow toast + log | 5 seconds |
| High | Red modal + siren | Until acknowledged |

**Tech Stack**: Python enums, logging

**Performance Metrics**:
- Latency: ~5ms per frame
- Memory: ~20MB (alert history)
- CPU: Negligible

---

## Backend Architecture

### FastAPI Server
```python
main.py
├── CORS middleware
├── Lifespan context manager (startup/shutdown)
├── Routes (api/routes.py)
│   ├── GET /health
│   ├── GET /api/status
│   ├── GET /api/camera-status
│   ├── GET /api/alert-history
│   └── WebSocket /api/ws
└── Agent Pipeline Service
```

### Agent Pipeline Service
```python
AgentPipeline (services/agent_pipeline.py)
├── Initialize all 6 agents
├── Main async loop:
│   ├── Frame → Acquisition → Enhancement → Detection
│   ├── Detection → Tracking → Scene → Threat
│   └── Broadcast to WebSocket clients
├── Shutdown all agents on app termination
└── Status reporting
```

### WebSocket Manager
```python
ConnectionManager (websocket/manager.py)
├── Connect/Disconnect client
├── Broadcast frame updates
├── Broadcast alerts
└── Handle disconnections gracefully
```

---

## Frontend Architecture

### React Dashboard

```
App.js (Main Entry)
├── useWebSocket() Hook
│   ├── Connect to ws://localhost:8000/api/ws
│   ├── Auto-reconnect with exponential backoff
│   └── Parse frame_update and alert messages
├── State Management
│   ├── frameData (current frame + analysis)
│   ├── alerts (recent alerts)
│   └── activeAlert (high-risk alert overlay)
└── Components
    ├── Dashboard.js (Main layout)
    │   ├── Live video feed (with bounding boxes)
    │   ├── Threat status indicator
    │   ├── System health metrics
    │   ├── Alert timeline chart
    │   └── Object statistics
    ├── AlertOverlay.js (High-risk modal)
    │   ├── Red flashing border
    │   ├── Siren notification
    │   └── Acknowledgment button
    ├── SystemHealth.js (Health metrics)
    ├── ObjectList.js (Tracked objects)
    └── AlertHistory.js (Alert log)
```

### WebSocket Message Format

**Frame Update**:
```json
{
  "type": "frame_update",
  "data": {
    "frame_id": 123,
    "timestamp": "2026-08-07T10:02:10Z",
    "fps": 29.5,
    "tracked_objects": [
      {
        "track_id": 1,
        "class_name": "mine",
        "risk_level": "high",
        "bbox": [x1, y1, x2, y2],
        "confidence": 0.96,
        "avg_speed": 2.5,
        "direction": "left"
      }
    ],
    "alerts": [
      {
        "alert_type": "high_risk",
        "track_id": 1,
        "class_name": "mine",
        "confidence": 0.96,
        "reason": "mine detected with 96% confidence"
      }
    ],
    "threat_level": {
      "level": "high",
      "status": "CRITICAL",
      "description": "1 high-risk object(s) detected"
    }
  }
}
```

**Alert**:
```json
{
  "type": "alert",
  "data": {
    "alert_type": "high_risk",
    "track_id": 1,
    "class_name": "mine",
    "confidence": 0.96
  }
}
```

---

## Database Schema

### PostgreSQL Tables

**alerts**
- `id` (PK)
- `alert_type` (high_risk, medium_risk, low_risk)
- `threat_level` (high, medium, low)
- `class_name` (mine, torpedo, fish, etc.)
- `confidence` (float)
- `track_id` (integer)
- `reason` (text)
- `severity` (critical, warning, info)
- `timestamp` (indexed)

**tracking_history**
- `id` (PK)
- `track_id` (indexed)
- `class_name`
- `frame_id`
- `bbox_x1, bbox_y1, bbox_x2, bbox_y2`
- `confidence`
- `speed`, `direction`
- `timestamp` (indexed)

**system_logs**
- `id` (PK)
- `level` (INFO, DEBUG, WARNING, ERROR)
- `agent_id` (indexed)
- `message` (text)
- `metadata` (JSONB)
- `timestamp` (indexed)

**system_metrics**
- `id` (PK)
- `fps`, `cpu_usage`, `gpu_usage`, `memory_usage`
- `detected_objects`, `tracked_objects`
- `current_threat_level`
- `timestamp` (indexed)

**object_statistics**
- `id` (PK)
- `class_name` (indexed)
- `count`, `avg_confidence`, `avg_speed`
- `timestamp` (indexed)

---

## Data Flow Diagram

```
┌─────────────────┐
│  USB Camera (30 FPS)
└────────┬────────┘
         │
    ┌────▼────────────────────────┐
    │ Agent 1: Acquisition        │  (5-10ms)
    │ Output: frame_bytes + meta  │
    └────┬───────────────────────┘
         │
    ┌────▼────────────────────────┐
    │ Agent 2: Enhancement        │  (15-30ms)
    │ Output: enhanced_frame_bytes│
    └────┬───────────────────────┘
         │
    ┌────▼────────────────────────┐
    │ Agent 3: Detection (YOLO)   │  (100-200ms)
    │ Output: [bbox, conf, class] │
    └────┬───────────────────────┘
         │
    ┌────▼────────────────────────┐
    │ Agent 4: Tracking           │  (10-20ms)
    │ Output: track_id, speed,    │
    │         direction, trajectory│
    └────┬───────────────────────┘
         │
    ┌────▼────────────────────────┐
    │ Agent 5: Scene Analysis     │  (5-10ms)
    │ Output: anomalies, stats    │
    └────┬───────────────────────┘
         │
    ┌────▼────────────────────────┐
    │ Agent 6: Threat Assessment  │  (5ms)
    │ Output: alerts with scores  │
    └────┬───────────────────────┘
         │
    ┌────▼────────────────────────┐
    │ FastAPI Backend             │
    ├────────────────────────────┤
    │ ├─ REST API                │
    │ ├─ WebSocket Server        │
    │ └─ Database Logging        │
    └────┬───────────────────────┘
         │
    ┌────▼────────────────────────┐
    │ React Dashboard             │
    ├────────────────────────────┤
    │ ├─ Live Video Rendering    │
    │ ├─ Bounding Boxes          │
    │ ├─ Alert Overlay (High)    │
    │ ├─ Charts & Metrics        │
    │ └─ Alert History           │
    └────────────────────────────┘

Total Latency: ~150-300ms (per frame)
FPS (End-to-End): 3-6 FPS on CPU
```

---

## Deployment Architecture

### Development Setup
```
localhost:3000 (Frontend)  <---->  localhost:8000/api (Backend)
                                   ├── /health
                                   ├── /api/status
                                   └── /api/ws (WebSocket)
```

### Production Setup (Recommended)
```
┌─────────────────────────────────┐
│   Nginx Reverse Proxy (443)     │
└────────────┬────────────────────┘
             │
    ┌────────▼────────────┐
    │  Gunicorn + FastAPI │
    │  (4 workers)        │
    └────────┬────────────┘
             │
    ┌────────▼────────────────────────┐
    │  Agent Pipeline                 │
    │  + PostgreSQL + Redis + RabbitMQ│
    └────────────────────────────────┘
```

---

## Performance Characteristics

### Throughput
- **Frames Processed**: 3-6 FPS (CPU-only)
- **Detections/Frame**: 0-20 objects
- **Tracked Objects**: 10-100 concurrent
- **Alerts/Minute**: 0-50 (varies with scene)

### Latency
| Component | Latency | Notes |
|-----------|---------|-------|
| Acquisition | 5-10ms | Frame capture |
| Enhancement | 15-30ms | Image processing |
| Detection | 100-200ms | YOLO inference |
| Tracking | 10-20ms | Distance calculation |
| Scene | 5-10ms | Anomaly detection |
| Threat | 5ms | Risk scoring |
| **Total** | **150-300ms** | Per-frame end-to-end |

### Memory Usage
| Component | Memory | Notes |
|-----------|--------|-------|
| YOLO Model | ~200MB | Loaded in memory |
| Frame Buffers | ~100MB | Current + previous frames |
| Tracking State | ~50-100MB | Per 100 objects |
| Dashboard | ~100MB | Browser (React) |
| **Total** | ~500-600MB | Typical system |

### CPU Usage (Single Core, CPU-Only)
- Idle: 5-10%
- Processing: 80-95%
- Bottleneck: YOLO inference (70% of total time)

---

## Future Enhancements

### Phase 2: Advanced Features
- [ ] Multi-camera support with calibration
- [ ] Sonar data fusion (multimodal)
- [ ] 3D underwater mapping with SLAM
- [ ] ROV autonomous mission integration
- [ ] Historical playback and analytics

### Phase 3: ML Improvements
- [ ] Custom model fine-tuning
- [ ] Unsupervised anomaly detection
- [ ] Behavior prediction
- [ ] Multi-task learning (detection + segmentation)

### Phase 4: Hardware
- [ ] NVIDIA GPU optimization (CUDA/TensorRT)
- [ ] Quantized model support (int8)
- [ ] Edge deployment (Jetson, Intel Movidius)
- [ ] Real-time segmentation

---

## References

- **YOLO Detection**: https://docs.ultralytics.com
- **WebRTC Streaming**: https://webrtc.org
- **FastAPI**: https://fastapi.tiangolo.com
- **React**: https://react.dev
- **PostgreSQL**: https://www.postgresql.org

---

*Built for underwater surveillance with AI-powered threat intelligence.*
