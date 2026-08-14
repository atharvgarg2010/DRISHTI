# Dashboard UI Specification

## Layout Overview

The DRISHTI co-pilot dashboard is divided into a three-pane responsive layout engineered for instant visual comprehension.

```
+-----------------------------------------------------------------------------------+
|                                DRISHTI DASHBOARD                                  |
+--------------------------------------------------+--------------------------------+
|                                                  | VEHICLE STATUS                 |
|                                                  | ------------------------------ |
| LEFT: CAMERA FEED                                | Speed:      60 km/h            |
|                                                  | Visibility: Low                |
| - Real-time video player canvas                  | Risk:       87%                |
| - Bounding boxes                                 | Action:     BRAKE              |
| - Tracking IDs (e.g., Person ID #5)              | ------------------------------ |
| - Trajectory lines                               | Active Hazards: 1              |
|                                                  | System Status: ONLINE          |
|                                                  |                                |
+--------------------------------------------------+--------------------------------+
| BOTTOM: REASONING PANEL                                                           |
| "Pedestrian predicted to enter vehicle path in 1.5 seconds"                       |
+-----------------------------------------------------------------------------------+
```

---

## Component Details

### 1. LEFT PANEL: Camera Feed & Overlay Canvas
- **Video Viewport**: High-resolution video stream canvas displaying the dashcam input.
- **Bounding Boxes**: Color-coded rectangles framing detected objects (Red = High Risk, Yellow = Caution, Green = Safe).
- **Tracking IDs**: Unique numerical labels attached to each tracked object (e.g., `Person #05`, `Dog #02`).
- **Trajectory Lines**: Visual prediction vectors extending from object centroids into their future projected positions.

---

### 2. RIGHT PANEL: Vehicle Status & Hazard Telemetry
- **Speed**: Current ego-vehicle speed (e.g., `60 km/h`).
- **Visibility**: Atmospheric visibility assessment (e.g., `Clear`, `Low`).
- **Risk Score**: Dynamic percentile hazard score (e.g., `87%`).
- **Action Recommendation**: Immediate driver instruction callout rendered in prominent high-contrast typography:
  - `SAFE` (Green)
  - `SLOW DOWN` (Yellow)
  - `BRAKE` (Red)

---

### 3. BOTTOM PANEL: Explainable Reasoning Callout
- **Natural Language Justification**: Concise, human-readable text explaining *why* a specific action was recommended.
- **Example**:
  > *"Pedestrian predicted to enter vehicle path"*
