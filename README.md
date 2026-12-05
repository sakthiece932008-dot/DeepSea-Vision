# DeepSea Vision - Underwater AI Surveillance System

A production-grade multi-agentic underwater AI analysis system for real-time threat detection, live tracking, and intelligent alert management.

## System Architecture

```
USB Camera / Sonar → Data Acquisition → Image Enhancement → Object Detection → 
Tracking → Scene Understanding → Threat Assessment → Dashboard + Alerts
```

## Key Features

- **7 AI Agents**: Acquisition, Enhancement, Detection, Tracking, Scene Analysis, Threat Assessment, Dashboard
- **Real-time Detection**: Fish, mines, torpedoes, pipelines, unknown objects
- **Multi-Object Tracking**: Per-object trajectory, speed, direction
- **Intelligent Alerts**: 
  - Green (Normal) - No action
  - Yellow (Medium) - Toast notification + log
  - Red (High) - Full-screen modal + siren + operator ack
- **Live WebRTC Dashboard**: Bounding boxes, FPS, threat scores, system health
- **Production Stack**: FastAPI, React, PostgreSQL, Redis, RabbitMQ

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Python + FastAPI |
| Frontend | React + Tailwind CSS |
| Streaming | WebRTC |
| Detection | YOLO (ONNX) + RT-DETR |
| Tracking | OCSORT / ByteTrack |
| Database | PostgreSQL |
| Cache | Redis |
| Message Broker | RabbitMQ |
| Enhancement | UWCNN (lightweight) |

## Folder Structure

```
DeepSeaVision/
├── agents/                   # AI Agents
│   ├── __init__.py
│   ├── acquisition_agent.py
│   ├── enhancement_agent.py
│   ├── detection_agent.py
│   ├── tracking_agent.py
│   ├── scene_agent.py
│   ├── threat_agent.py
│   └── dashboard_agent.py
├── backend/                  # FastAPI Backend
│   ├── __init__.py
│   ├── main.py
│   ├── api/
│   ├── services/
│   ├── models/
│   └── websocket/
├── frontend/                 # React Dashboard
│   ├── src/
│   ├── public/
│   └── package.json
├── database/                 # DB Scripts & Migrations
│   ├── schema.sql
│   └── migrations/
├── configs/                  # Configuration Files
│   ├── agent_config.yaml
│   ├── alert_config.yaml
│   └── .env.example
├── weights/                  # Pre-trained Model Weights
├── logs/                     # Application Logs
├── videos/                   # Test/Sample Videos
├── utils/                    # Utility Functions
├── docs/                     # Documentation
├── requirements.txt
└── README.md
```

## Alert Thresholds

- **Low Risk**: Confidence < 60% (Fish, Coral, Rocks)
- **Medium Risk**: Confidence 60–89% OR Unknown object with confidence ≥70%
- **High Risk**: Confidence ≥90% (Mines, Torpedoes, Hazardous Objects)

## Getting Started

1. Clone repository
2. `pip install -r requirements.txt`
3. Configure `.env` (DB, message broker, USB camera)
4. Run agents: `python -m agents.acquisition_agent`
5. Start backend: `uvicorn backend.main:app --reload`
6. Start frontend: `npm start`

## GitHub Pages

The React dashboard is deployed to GitHub Pages by `.github/workflows/deploy-pages.yml` when changes are pushed to `simple`. In repository **Settings → Pages**, select **GitHub Actions** as the build and deployment source.

GitHub Pages hosts only the static frontend; the FastAPI backend, camera access, and AI pipeline must run separately. To connect the deployed dashboard to a hosted backend, set the repository Actions variable `DEEPSEA_API_URL` to that backend's HTTPS origin. Its `/api/ws` endpoint must allow WebSocket connections from the Pages site.

## Phase Breakdown

- **Phase 1**: Agents 1–3 (acquisition, enhancement, detection)
- **Phase 2**: Agents 4–6 + Backend infrastructure (tracking, scene, threat, API, DB, cache)
- **Phase 3**: Agent 7 + Frontend (dashboard, alerts, e2e testing)

---

*Built for underwater surveillance with AI-powered threat intelligence.*

