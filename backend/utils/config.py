"""
DRISHTI Backend — Central Configuration
All tunable constants live here. Adjust these to tune system behavior.
"""

import os

# ──────────────────────────────────────────────────────────────
# VIDEO SOURCE
# ──────────────────────────────────────────────────────────────

# Path to dashcam video file in project root folder.
# Set to 0 to use webcam.
VIDEO_SOURCE = os.path.join(os.path.dirname(__file__), "..", "..", "Sample2.mp4")

# ──────────────────────────────────────────────────────────────
# DETECTION (YOLOv8n — optimized for Intel Iris Xe CPU)
# ──────────────────────────────────────────────────────────────

# Model: yolov8n.pt is auto-downloaded by ultralytics on first run.
# For OpenVINO acceleration on Intel Iris Xe, export first:
#   from ultralytics import YOLO
#   YOLO("yolov8n.pt").export(format="openvino")
#   Then set YOLO_MODEL = "yolov8n_openvino_model/"
YOLO_MODEL = "yolov8n.pt"

# Detection confidence threshold. Lower = more detections, earlier warning for cattle/bulls.
DETECTION_CONF = 0.20

# Inference resolution. 416 is ~40% faster than 640 on CPU with minimal accuracy loss.
DETECTION_IMGSZ = 416

# Process every Nth frame. 2 = half FPS, keeps CPU under control.
FRAME_SKIP = 2

# COCO class IDs we care about (everything else is ignored)
# 0=person, 1=bicycle, 2=car, 3=motorcycle, 5=bus, 6=train, 7=truck,
# 15=cat, 16=dog, 17=horse, 18=sheep, 19=cow
RELEVANT_CLASSES = {0, 1, 2, 3, 5, 7, 15, 16, 17, 18, 19}

# ── Indian Road Infrastructure & Hazard Extension ──────────────────
# Allows decoupling and loading a specialized infrastructure weights checkpoint
INFRASTRUCTURE_MODEL_PATH = None  # e.g., "weights/yolov8_indian_roads_pothole.pt"
INDIAN_INFRASTRUCTURE_CLASSES = {"pothole", "speed_breaker", "barricade", "debris", "water_logging", "construction"}


# ──────────────────────────────────────────────────────────────
# TRACKING (Kalman Filter + IoU matching)
# ──────────────────────────────────────────────────────────────

# Frames a track can go undetected before being dropped (increased for Indian road occlusions)
MAX_DISAPPEARED = 25

# IoU threshold to consider two boxes the same object
IOU_THRESHOLD = 0.25

# Min frames seen before a track appears in the output (prevents noise)
MIN_HITS = 2

# Max position history to retain per track (for trajectory line drawing)
MAX_HISTORY = 25

# ──────────────────────────────────────────────────────────────
# TRAJECTORY ENGINE
# ──────────────────────────────────────────────────────────────

# Vehicle forward corridor — center fraction of frame width
# Objects in this band are considered "in the vehicle's path"
CORRIDOR_FRACTION = 0.38

# Time steps (seconds) for future position prediction
TRAJECTORY_TIME_STEPS = [0.5, 1.0, 1.5, 2.0]

# Velocity smoothing — how many recent frames to average velocity over
VELOCITY_SMOOTH_FRAMES = 5

# ──────────────────────────────────────────────────────────────
# RISK ENGINE WEIGHTS
# ──────────────────────────────────────────────────────────────

# Danger severity by YOLO / Infrastructure class name
SEVERITY_WEIGHTS = {
    "pothole":         10,
    "barricade":       10,
    "water_logging":   10,
    "person":          10,
    "cow":             10,
    "cattle / bull":   10,
    "horse":           10,
    "dog":             10,
    "speed_breaker":   9,
    "construction":    9,
    "sheep":           9,
    "motorcycle":      9,
    "debris":          8,
    "cat":             8,
    "bus":             8,
    "truck":           8,
    "car":             7,
    "bicycle":         7,
    "rider":           6,
    "default":         5,
}

# Trajectory interaction → factor (used in risk formula)
TRAJECTORY_FACTORS = {
    "direct":    1.0,   # Object is currently in vehicle path
    "near":      0.55,  # Object trajectory will enter vehicle path
    "diverging": 0.10,  # Object moving away / no intersection
}

# Visibility → multiplier
VISIBILITY_MULTIPLIERS = {
    "Clear":    1.0,
    "Moderate": 1.25,
    "Low":      1.5,
}

# Speed brackets → multiplier
SPEED_BRACKETS = [
    (30,   1.0),
    (60,   1.3),
    (1e9,  1.6),
]

# Final scaling factor: risk_score = raw × RISK_SCALE_FACTOR (clamped 0–100)
RISK_SCALE_FACTOR = 5.0

# Risk score → level thresholds
RISK_THRESHOLD_SAFE   = 30
RISK_THRESHOLD_CAUTION = 70

# ──────────────────────────────────────────────────────────────
# VISIBILITY ESTIMATION (OpenCV-based)
# ──────────────────────────────────────────────────────────────

# Laplacian variance (sharpness) thresholds
# Sample video is foggy/overcast — lower thresholds to avoid false "Low" flags
SHARPNESS_LOW      = 25
SHARPNESS_MODERATE = 70

# Frame mean brightness thresholds
# Raised BRIGHTNESS_BRIGHT to 240 because overcast sky washes out the frame
BRIGHTNESS_DARK    = 40
BRIGHTNESS_BRIGHT  = 240

# ──────────────────────────────────────────────────────────────
# FRAME RENDERING & STREAMING
# ──────────────────────────────────────────────────────────────

# Output frame resolution sent over WebSocket
OUTPUT_WIDTH  = 640
OUTPUT_HEIGHT = 360

# JPEG quality (75 = good visual, ~25–35 KB per frame)
JPEG_QUALITY = 75

# WebSocket stream target interval (seconds)
# At 12–15 FPS effective detection, aiming for ~20 FPS send rate is fine
STREAM_INTERVAL = 0.05
