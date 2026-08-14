# Development Plan

## Project Execution Phases

The DRISHTI prototype development roadmap is structured into 4 sequential phases focused on delivering a working predictive road safety co-pilot.

```
+-----------------------------------------------------------------------------------+
|                            DEVELOPMENT ROADMAP                                    |
+-------------------+-------------------+--------------------+----------------------+
| Phase 1: Specs &  | Phase 2: AI &     | Phase 3: Risk &    | Phase 4: Frontend UI |
| Foundation        | Perception        | Physics Engines    | & Integration        |
+-------------------+-------------------+--------------------+----------------------+
| System specs,     | YOLO11/v8 setup,  | Velocity vectors,  | React + Vite dashboard|
| dataset prep &    | ByteTrack ID      | risk calculation   | Canvas overlays,     |
| architecture      | tracking pipeline | formula & logic    | WebSocket telemetry  |
+-------------------+-------------------+--------------------+----------------------+
```

---

## Phase Breakdown

### Phase 1: Architecture & Data Preparation (Current)
- Complete technical specifications and architectural documentation.
- Source test dashcam video datasets covering Indian road conditions (stray animals, pedestrians, fog, mixed traffic).

### Phase 2: Perception & Tracking Pipeline
- Integrate YOLO11n / YOLOv8n object detection model.
- Configure ByteTrack for object identity persistence across frames.
- Output normalized bounding box coordinates and object class labels.

### Phase 3: Trajectory & Risk Engine Implementation
- Build physics-based velocity vector calculator ($V = P_0 - P_{\text{prev}}$).
- Implement trajectory projection ($P(t) = P_0 + V \cdot t$).
- Develop multi-factor risk formula incorporating object danger weights, trajectory interaction, visibility, and vehicle speed.

### Phase 4: Web Dashboard & System Integration
- Develop React + Vite + Tailwind CSS dashboard matching the UI specification.
- Integrate HTML5 Canvas / SVG overlay rendering for bounding boxes, tracking IDs, and trajectory lines.
- Implement FastAPI WebSocket telemetry backend connecting perception outputs to the frontend UI.
- Validate system performance against demo requirements.
