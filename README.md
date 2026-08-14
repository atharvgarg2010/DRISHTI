# DRISHTI
## Dynamic Road Intelligence & Safety Technology Interface

[![Target Domain](https://img.shields.io/badge/Domain-Indian%20Road%20Safety-orange.svg)](#vision)
[![Perception Engine](https://img.shields.io/badge/AI-YOLO11%20%7C%20ByteTrack-blue.svg)](#main-pipeline)
[![Backend](https://img.shields.io/badge/Backend-FastAPI%20%7C%20Python-green.svg)](#tech-stack)
[![Frontend](https://img.shields.io/badge/Frontend-React%20%7C%20Vite%20%7C%20Tailwind-purple.svg)](#ui-specification)

---

## Vision

**DRISHTI** is an AI-powered road safety intelligence system designed specifically for Indian road conditions.

The system does not replace the driver. It acts as an **intelligent co-pilot** that detects hazards, predicts possible interactions, evaluates risk in real-time, and provides clear, explainable driving recommendations.

---

## Core Idea

Current vehicle safety systems focus primarily on simple object detection (knowing *that* something is there).

DRISHTI goes beyond detection by understanding contextual safety metrics:

- **What is ahead?** (Object identification: person, stray animal, vehicle, obstacle)
- **Is it moving?** (Multi-frame tracking & identity persistence)
- **Is its path crossing the vehicle?** (Physics-based trajectory projection)
- **How dangerous is the situation?** (Multi-factor risk evaluation combining speed, visibility, severity, and trajectory intersection)
- **What should the driver do?** (Actionable, explainable driver recommendation: `SAFE`, `SLOW DOWN`, or `BRAKE`)

---

## Main Pipeline

```
+-----------------------------------------------------------------------------------+
|                              DRISHTI SYSTEM PIPELINE                              |
+-------------------+-------------------+--------------------+----------------------+
|  Camera Feed      |  YOLO Detection   |  Object Tracking   | Trajectory Predict   |
+-------------------+-------------------+--------------------+----------------------+
| Dashcam / Video   | YOLO11n / YOLOv8n | ByteTrack ID       | Physics Vector       |
| Input Stream      | Bounding Boxes    | Persistence        | P(t) = P0 + V*t      |
+-------------------+-------------------+--------------------+----------------------+
         |                   |                   |                    |
         v                   v                   v                    v
+-------------------+-------------------+-------------------------------------------+
| Context Analysis  |  Risk Calculation | Driver Recommendation                     |
+-------------------+-------------------+-------------------------------------------+
| Speed, Visibility | Multi-factor Risk | SAFE (0-30%)                              |
| & Environment     | Score (0 - 100%)  | SLOW DOWN / CAUTION (30-70%)              |
|                   |                   | BRAKE WARNING (70-100%)                   |
+-------------------+-------------------+-------------------------------------------+
```

---

## Goal

The objective of DRISHTI is to create a working prototype demonstrating **predictive road safety intelligence** tailored to dynamic, mixed-traffic environments.

---

## System Documentation Index

| Document | Description | Link |
| :--- | :--- | :--- |
| **Product Vision** | Strategic vision & co-pilot philosophy | [PRODUCT_VISION.md](file:///r:/DRISHTI/PRODUCT_VISION.md) |
| **Problem Statement** | Unique challenges of Indian road environments | [PROBLEM_STATEMENT.md](file:///r:/DRISHTI/PROBLEM_STATEMENT.md) |
| **System Architecture** | Multi-tier system layers (Input to Decision) | [SYSTEM_ARCHITECTURE.md](file:///r:/DRISHTI/SYSTEM_ARCHITECTURE.md) |
| **AI Pipeline** | YOLO11 detection, ByteTrack & explainable rule logic | [AI_PIPELINE.md](file:///r:/DRISHTI/AI_PIPELINE.md) |
| **Trajectory Engine** | Physics-based kinematic trajectory prediction | [TRAJECTORY_ENGINE.md](file:///r:/DRISHTI/TRAJECTORY_ENGINE.md) |
| **Risk Engine** | Multi-factor hazard formula & severity thresholds | [RISK_ENGINE.md](file:///r:/DRISHTI/RISK_ENGINE.md) |
| **Tech Stack** | Technologies, frameworks & development philosophy | [TECH_STACK.md](file:///r:/DRISHTI/TECH_STACK.md) |
| **Demo Requirements** | Prototype demonstration scenario & output breakdown | [DEMO_REQUIREMENTS.md](file:///r:/DRISHTI/DEMO_REQUIREMENTS.md) |
| **UI Specification** | Dashboard wireframe, vehicle status & reasoning panel | [UI_SPECIFICATION.md](file:///r:/DRISHTI/UI_SPECIFICATION.md) |
| **Development Plan** | Prototype execution phases & milestone goals | [DEVELOPMENT_PLAN.md](file:///r:/DRISHTI/DEVELOPMENT_PLAN.md) |
| **Limitations** | Current prototype boundaries & future roadmap | [LIMITATIONS.md](file:///r:/DRISHTI/LIMITATIONS.md) |
