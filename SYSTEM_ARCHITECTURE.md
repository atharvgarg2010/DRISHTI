# System Architecture

DRISHTI is organized into a modular, multi-tier pipeline extending from raw video frame ingestion to real-time driver decision recommendations.

```mermaid
flowchart TD
    subgraph Input["1. Input Layer"]
        CAM["Dashcam Video / Camera Stream"]
        F_CAN["(Future) Vehicle CAN Data"]
        F_WX["(Future) Weather Sensors / GPS"]
    end

    subgraph Perception["2. Perception Layer"]
        CAM --> YOLO["YOLO11 / YOLOv8 Neural Model"]
        YOLO --> DET_OUT["Detection Output: Class, Confidence, Bounding Box"]
    end

    subgraph Tracking["3. Tracking Layer"]
        DET_OUT --> BYTETRACK["ByteTrack Multi-Object Tracker"]
        BYTETRACK --> TRACK_OUT["Identity Persistence: Object ID & Trajectory History"]
    end

    subgraph Intelligence["4. Intelligence Layer"]
        TRACK_OUT --> TRAJ["Trajectory Prediction Engine"]
        TRACK_OUT --> VIS["Visibility Estimation Engine"]
        TRAJ --> RISK["Risk Engine"]
        VIS --> RISK
    end

    subgraph Decision["5. Decision Layer"]
        RISK --> DECISION["Driver Recommendation: SAFE | SLOW DOWN | BRAKE"]
    end
```

---

## Layer Specifications

### 1. Input Layer

**Current Source**:
- Dashcam video stream
- Real-time camera feed

**Future Integration Capabilities**:
- Vehicle CAN bus data (real-time vehicle speed, steering angle, braking state)
- Environmental & Weather sensors (ambient light level, moisture, fog density)
- GPS geolocation and road curvature map data

---

### 2. Perception Layer

- **Technology**: YOLO11 / YOLOv8
- **Purpose**: Detect road entities in real-time.
- **Output Parameters**:
  - `Class`: Object classification (person, animal, vehicle, motorcycle, bicycle, obstacle)
  - `Confidence`: Model detection probability ($0.0 \dots 1.0$)
  - `Bounding Box`: Coordinates $(x_{\text{min}}, y_{\text{min}}, x_{\text{max}}, y_{\text{max}})$

---

### 3. Tracking Layer

- **Technology**: ByteTrack
- **Purpose**: Maintain object identity across consecutive video frames to determine direction and velocity.
- **Example Trace**:
  - Object: `Person ID 5`
  - Frame 1: Position $(x_1, y_1)$
  - Frame 20: Position $(x_{20}, y_{20})$ -> Derived Motion Vector $\vec{V}$

---

### 4. Intelligence Layer

Contains three core computational engines:

1. **Trajectory Prediction**: Physics-based projection of future spatial movement paths.
2. **Visibility Estimation**: Assessment of environmental atmospheric clarity (Clear vs. Foggy/Low Visibility).
3. **Risk Engine**: Mathematical synthesis evaluating potential path intersections, vehicle speed, and hazard severity.

---

### 5. Decision Layer

Synthesizes intelligence data into immediate, explainable driver recommendations:

- `SAFE`: Path is clear; normal driving conditions ($0 - 30\%$ risk score).
- `SLOW DOWN`: Caution advised; potential hazard trajectory approaching lane ($30 - 70\%$ risk score).
- `BRAKE`: Critical hazard warning; immediate braking required to avoid collision ($70 - 100\%$ risk score).
