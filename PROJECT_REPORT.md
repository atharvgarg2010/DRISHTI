# DRISHTI — Project Report

## Dynamic Road Intelligence & Safety Technology Interface

---

## 1. Overview

DRISHTI is an **AI-powered road safety co-pilot** purpose-built for Indian road conditions. Unlike standard ADAS systems trained on Western highways, DRISHTI handles unpredictable entities (stray cattle, jaywalking pedestrians, mixed traffic) by combining **YOLO-based perception** with **physics-based explainable risk logic**.

The system processes dashcam video in real time, detects & tracks objects, predicts their trajectories, evaluates collision risk using a multi-factor formula, and delivers transparent driving recommendations: `SAFE`, `SLOW DOWN`, or `BRAKE`.

---

## 2. Team Contributions

### anti-gravity — Backend (Python / FastAPI / CV)

| Module | File | What It Does |
|---|---|---|
| **Detection** | `backend/core/detector.py` | YOLOv8n wrapper — detects persons, animals, vehicles from COCO classes, filters to road-relevant classes |
| **Tracking** | `backend/core/tracker.py` | ByteTrack-style multi-object tracker with Kalman filter + IoU Hungarian matching (clean Python, no Cython deps) |
| **Trajectory** | `backend/core/trajectory.py` | Physics-based kinematic prediction: `P(t) = P₀ + V·t`, classifies interaction as direct/near/diverging |
| **Visibility** | `backend/core/visibility.py` | Laplacian sharpness + brightness/contrast metrics → Clear / Moderate / Low |
| **Risk Engine** | `backend/core/risk_engine.py` | Multi-factor formula: `severity × trajectory × visibility × speed`, with livestock safety override (≥75% for strays) |
| **Drawing** | `backend/utils/drawing.py` | OpenCV overlay engine — bounding boxes (color-coded by risk), trajectory history lines, predicted paths, corridor, HUD badge |
| **Config** | `backend/utils/config.py` | Centralized constants — model path, detection thresholds, risk weights, speed brackets, visibility thresholds |
| **Server** | `backend/main.py` | FastAPI + WebSocket server. Runs pipeline in background thread, streams JPEG frames + JSON telemetry to frontend. Handles speed slider input from UI |
| **Dependencies** | `backend/requirements.txt` | ultralytics, opencv-python, numpy, fastapi, uvicorn, websockets, scipy |

### you (opencode) — Frontend Landing Page (React / Vite / Tailwind)

| Component | File | What It Does |
|---|---|---|
| **Navbar** | `frontend/src/components/Navbar.jsx` | Fixed glass-morphism nav, smooth scroll links, mobile hamburger, CTA button |
| **Hero** | `frontend/src/components/Hero.jsx` | Full-screen hero with grid background, gradient "Co-Pilot" text, stat cards, animated floating dashboard preview |
| **Problem** | `frontend/src/components/Problem.jsx` | 3 challenge cards (Animals, Visibility, Mixed Traffic) + dark CTA banner on limited reaction time |
| **Pipeline** | `frontend/src/components/Pipeline.jsx` | 6-step visual pipeline (Camera Feed → Driver Action) with decision matrix legend |
| **Features** | `frontend/src/components/Features.jsx` | 6 capability cards — Detection, Tracking, Trajectory, Risk, Explainable AI, WebSocket |
| **Tech Stack** | `frontend/src/components/TechStack.jsx` | 4-column tech categories with left-border accent |
| **Footer** | `frontend/src/components/Footer.jsx` | Dark footer with branding and links |
| **App** | `frontend/src/App.jsx` | Composes all sections in order |
| **Config** | `frontend/tailwind.config.js`, `frontend/postcss.config.js`, `frontend/index.html`, `frontend/src/index.css`, `frontend/src/main.jsx` | Build tooling and base styles |

---

## 3. System Architecture

```
Camera Feed → YOLO Detection → ByteTrack Tracking → Trajectory Prediction
                                                          ↓
Driver Action ← Risk Classification ← Risk Engine ← Visibility Est.
```

### Pipeline Flow (backend)
1. **VideoCapture** reads frames (from file or webcam)
2. **Detector** runs YOLOv8n, filters to road-relevant COCO classes
3. **Tracker** runs ByteTrack-style IoU matching with Kalman filter (2-stage: high + low confidence)
4. **TrajectoryEngine** projects future positions using `P(t) = P₀ + V·t` and classifies interaction
5. **VisibilityEstimator** evaluates frame sharpness/brightness/contrast
6. **RiskEngine** computes `score = severity × traj_factor × vis_factor × speed_factor` (clamped 0–100)
7. **DrawingEngine** annotates frame with bounding boxes, labels, history lines, predicted paths, risk HUD
8. **WebSocket** streams base64 JPEG + JSON telemetry to frontend

### Decision Matrix
| Risk Score | Level | Recommendation |
|---|---|---|
| 0–30% | SAFE | Continue driving |
| 30–70% | CAUTION | SLOW DOWN |
| 70–100% | HIGH_RISK | BRAKE |

---

## 4. Tech Stack

| Layer | Technology |
|---|---|
| AI Perception | YOLO11n / YOLOv8n (ultralytics) |
| Tracking | ByteTrack (Kalman Filter + Hungarian IoU, custom Python) |
| Computer Vision | OpenCV, NumPy |
| Backend | Python 3.11, FastAPI, WebSockets |
| Frontend | React 18, Vite 5, Tailwind CSS 3 |
| Visualization | HTML5 Canvas, SVG overlays, OpenCV drawing |

---

## 5. Key Design Decisions

- **Explainability**: AI handles perception only; all decisions use deterministic physics formulas. Every warning includes a natural language reason.
- **Livestock Safety Override**: Stray animals near vehicle path force risk ≥75%, ensuring BRAKE warnings for India's cattle/dog road hazards.
- **Clean ByteTrack**: Reimplemented in pure Python (no Cython build failures on Windows) with identical algorithm logic.
- **Frame Skipping**: Every 2nd frame processed to keep CPU load manageable on Intel Iris Xe hardware.
- **Backend Rendering**: All annotations drawn server-side via OpenCV; frontend just displays JPEGs — no canvas math in the browser.

---

## 6. Current Status

| Area | Status |
|---|---|
| Backend pipeline (detect → track → predict → risk → draw) | Complete |
| WebSocket streaming | Complete |
| Speed slider control from UI | Complete |
| Landing page (React/Vite/Tailwind) | Complete |
| Phase 1–3 (Specs, AI Perception, Risk/Physics Engines) | Complete |
| Phase 4 (Dashboard UI & Integration) | Landing page done, dashboard UI pending |
| Production dashboard (camera feed + telemetry panel) | **Not yet built** — next milestone |

---

## 7. File Tree

```
R:\DRISHTI\
├── AI_PIPELINE.md
├── DEMO_REQUIREMENTS.md
├── DEVELOPMENT_PLAN.md
├── LIMITATIONS.md
├── PROBLEM_STATEMENT.md
├── PRODUCT_VISION.md
├── PROJECT_REPORT.md           ← this file
├── README.md
├── RISK_ENGINE.md
├── SYSTEM_ARCHITECTURE.md
├── TECH_STACK.md
├── TRAJECTORY_ENGINE.md
├── UI_SPECIFICATION.md
├── sample.mp4
├── assets/preview/             (4 preview frames)
├── backend/
│   ├── main.py                 FastAPI WebSocket server + pipeline thread
│   ├── requirements.txt
│   ├── yolov8n.pt
│   ├── core/
│   │   ├── detector.py         YOLOv8n detection
│   │   ├── tracker.py          ByteTrack-style Kalman + IoU tracker
│   │   ├── trajectory.py       Physics-based path prediction
│   │   ├── risk_engine.py      Multi-factor risk formula
│   │   ├── visibility.py       Sharpness/brightness/contrast estimator
│   │   └── __init__.py
│   └── utils/
│       ├── config.py           Central configuration
│       ├── drawing.py          OpenCV overlay annotations
│       └── __init__.py
└── frontend/
    ├── index.html
    ├── package.json
    ├── postcss.config.js
    ├── tailwind.config.js
    ├── vite.config.js
    ├── public/drishti-icon.svg
    └── src/
        ├── main.jsx
        ├── index.css
        ├── App.jsx
        └── components/
            ├── Navbar.jsx
            ├── Hero.jsx
            ├── Problem.jsx
            ├── Pipeline.jsx
            ├── Features.jsx
            ├── TechStack.jsx
            └── Footer.jsx
```

---

## 8. Next Steps

- Build the production dashboard UI (camera feed viewport with bounding box overlays, telemetry sidebar with risk score/speed/visibility, reasoning panel at bottom) as specified in `UI_SPECIFICATION.md`
- Integrate frontend with backend WebSocket (`ws://localhost:8000/ws`)
- Add video file playback controls (play/pause, seek, speed slider)
- Implement the three-pane layout from `UI_SPECIFICATION.md`

---

*Report generated on 29 July 2026*
