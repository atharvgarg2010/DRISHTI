# Problem Statement

## Indian Road Challenges

Indian roads present unique, highly dynamic driving challenges that standard international driver assistance systems are not designed to handle:

- **Unpredictable animal movement** (stray cattle, dogs crossing highways unexpectedly)
- **Pedestrians crossing roads randomly** (lack of designated crosswalks or sudden jaywalking)
- **Poor visibility due to fog**, smog, monsoon downpours, or unlit rural roads
- **Road debris** and unrecorded road hazards
- **Unmarked obstacles** (speed bumps without reflective markings, stalled vehicles)
- **Mixed traffic patterns** (heterogeneous mix of auto-rickshaws, bicycles, motorcycles, heavy trucks, and pedestrians sharing the same lane)

---

## The Core Problem: Limited Reaction Time

Most road accidents occur not because obstacles are invisible, but because **drivers have limited reaction time** when faced with sudden, non-linear movements in poor visibility or at high speeds.

Existing collision warning systems focus mainly on basic **object detection**—identifying that a vehicle or pedestrian exists in a camera frame.

### The Missing Layer

Existing solutions stop at detection. The critical missing layer in modern road safety is:

> **"Understanding whether a detected object creates a real risk."**

Simply detecting a dog on the roadside is insufficient if the dog is stationary. However, if the dog is moving towards the active driving lane at $3 \text{ m/s}$, it becomes a critical hazard requiring immediate driver action.

---

## How DRISHTI Solves This

DRISHTI bridges this gap by combining three integrated layers:

1. **Computer Vision**: Detecting and identifying entities in real-time under varying conditions.
2. **Motion Prediction**: Tracking objects across frames and projecting future trajectory paths using physics.
3. **Explainable Risk Analysis**: Calculating dynamic multi-factor risk scores and delivering clear, actionable recommendations (`SAFE`, `SLOW DOWN`, `BRAKE`) to the driver.
