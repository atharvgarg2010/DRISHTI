# Demo Requirements

## Overview

The DRISHTI prototype demonstration provides a real-time visual proof-of-concept showing how dashcam video feeds are transformed into explainable road safety recommendations.

---

## Prototype Demonstration Requirements

The working demo must visually display the following 5 key features simultaneously:

```
+-----------------------------------------------------------------------------------+
|                           DEMO OUTPUT CAPABILITIES                                |
+-------------------+-------------------+--------------------+----------------------+
| 1. Dashcam Ingest | 2. Real-Time Detect| 3. Object Tracking | 4. Trajectory Line   |
+-------------------+-------------------+--------------------+----------------------+
| Video stream input| Bounding boxes    | Unique IDs         | Predicted path       |
| (MP4 / Web camera)| (Person, Dog)     | (Person #5, Dog #2)| forward vectors      |
+-------------------+-------------------+--------------------+----------------------+
                                         |
                                         v
+-----------------------------------------------------------------------------------+
| 5. Risk Score & Explainable Reasoning Panel                                       |
+-----------------------------------------------------------------------------------+
| Status: WARNING | Speed: 60 km/h | Visibility: Low | Risk: 87% | Action: SLOW DOWN  |
| Reasoning: "Dog crossing predicted in vehicle path"                               |
+-----------------------------------------------------------------------------------+
```

1. **Dashcam Video Input**: Playback of real-world Indian road driving video or camera feed input.
2. **Real-Time Detection**: Dynamic bounding box overlays highlighting detected road entities (e.g., `Person detected`, `Dog detected`).
3. **Object Tracking**: Persistent tracking IDs rendered directly above detected objects (e.g., `Dog ID #02`).
4. **Trajectory Prediction**: Visual vector lines projecting the predicted future trajectory path of moving entities.
5. **Risk Score & Reasoning Panel**: Live telemetry sidebar displaying calculated parameters and recommendation output.

---

## Concrete Demonstration Scenario Example

### Scenario Input & Live Display Data

- **Active Video**: Highway dashcam footage during foggy conditions.
- **Detected Hazard**: Stray Dog approaching roadside.
- **System Telemetry Panel Output**:

```text
=====================================================
               DRISHTI CO-PILOT ALERT
=====================================================
 STATUS:        WARNING (CAUTION)
 HAZARD:        Dog crossing predicted
 SPEED:         60 km/h
 VISIBILITY:    Low (Fog detected - 1.5x Multiplier)
 RISK SCORE:    87%
-----------------------------------------------------
 RECOMMENDATION: SLOW DOWN
 REASONING:     "Dog ID #02 predicted to enter vehicle 
                lane in 1.8 seconds"
=====================================================
```
