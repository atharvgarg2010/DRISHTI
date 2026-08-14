# AI Pipeline

## Object Detection

### Model Selection
- **Model**: YOLO11n / YOLOv8n (Nano variants)

### Architectural Rationale
- **Fast Inference**: Nano architecture minimizes computational overhead for edge deployment.
- **Real-Time Performance**: Sustains $>30 \text{ FPS}$ execution on standard edge hardware.
- **Pretrained Weights**: Leverages pretrained weights fine-tuned for transportation and pedestrian classes.

---

### Detected Objects Priority Matrix

DRISHTI categorizes detected objects into prioritized safety tiers based on vulnerability and unpredictable movement characteristics:

| Priority Level | Object Classes | Rationale & Characteristics |
| :--- | :--- | :--- |
| **HIGH** | `Person`, `Animal`, `Motorcycle` | High vulnerability, unpredictable direction changes, non-linear acceleration. |
| **MEDIUM** | `Vehicle`, `Bicycle` | Higher mass, predictable lane adherence, standard movement patterns. |
| **LOW** | `Static Objects` (Barricades, Debris) | Stationary positional state, zero velocity vector. |

---

## Tracking Pipeline

- **Algorithm**: ByteTrack
- **Purpose**: Convert frame-by-frame 2D detections into persistent moving objects with unique tracking IDs.
- **Mechanism**: Correlates high and low confidence bounding boxes across consecutive frames using Kalman filter trajectory state estimation, preventing loss of identity during brief occlusions.

---

## No End-to-End AI Decision Making

DRISHTI strictly adheres to an **explainable safety architecture**:

```
+-----------------------------------------------------------------------------------+
|                        EXPLAINABLE DECISION DESIGN PATTERN                        |
+-----------------------------------------+-----------------------------------------+
|             AI PERCEPTION               |          PHYSICS & RULES ENGINE         |
+-----------------------------------------+-----------------------------------------+
| - Object Classification                 | - Trajectory Projection P(t) = P0 + V*t |
| - Bounding Box Coordinates              | - Mathematical Path Intersection        |
| - Tracking Identity Persistence         | - Multi-factor Risk Equation            |
| (Deep Learning Domain)                  | (Deterministic & Explainable Domain)    |
+-----------------------------------------+-----------------------------------------+
```

- Safety decisions are **100% explainable** and audit-ready.
- **AI performs perception** (computer vision, object detection, identity tracking).
- **Physics and deterministic rules perform decision making** (trajectory calculation, risk scoring, recommendation dispatch).
