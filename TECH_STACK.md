# Technology Stack

## Technology Matrix

```
+-----------------------------------------------------------------------------------+
|                            DRISHTI TECH STACK OVERVIEW                            |
+-------------------+-------------------+--------------------+----------------------+
|  Perception & AI  | Backend Engine    | Frontend Dashboard | Visualization        |
+-------------------+-------------------+--------------------+----------------------+
| YOLO11n / YOLOv8n | Python 3.11       | React 18           | Canvas API           |
| OpenCV            | FastAPI           | Vite               | React Components     |
| ByteTrack         | WebSockets        | Tailwind CSS       | SVG Overlays         |
+-------------------+-------------------+--------------------+----------------------+
```

---

## AI & Computer Vision

- **YOLO11n / YOLOv8n**: Lightweight object detection models optimized for real-time inference on edge and host processors.
- **OpenCV**: Computer vision utility library for frame grabbing, image processing, letterboxing, and drawing overlay graphics.
- **ByteTrack**: Multi-object tracking framework to maintain consistent identity tracking IDs across video frames.

---

## Backend Engine

- **Python**: Core programming language for rapid prototyping and AI integration.
- **FastAPI**: Asynchronous Python web framework serving REST endpoints and high-performance WebSocket telemetry feeds to the frontend.

---

## Frontend Dashboard

- **React**: Component-based UI framework for rendering reactive user interfaces.
- **Vite**: Next-generation frontend tooling providing rapid module bundling and hot module replacement (HMR).
- **Tailwind CSS**: Utility-first CSS framework for custom glassmorphism styling and dark-mode dashboards.

---

## Visualization Layer

- **HTML5 Canvas API / React Components**: High-performance canvas rendering for drawing real-time video overlays, bounding boxes, object tracking IDs, and trajectory vector lines.

---

## Development Philosophy

1. **Simple**: Avoid unnecessary architectural complexity. Build lean, modular microservices.
2. **Explainable**: Prefer transparent physics-based decision logic over black-box decision models.
3. **Reliable**: Ensure real-time performance and fault tolerance under low visibility and edge case scenarios.
