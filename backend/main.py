"""
DRISHTI Backend — FastAPI WebSocket Server (main.py)

Entry point. Starts the video processing pipeline in a background thread
and streams annotated frames + telemetry to the React frontend via WebSocket.

Architecture:
  Background Thread → processes video frames → puts JSON payloads into queue
  WebSocket Handler → drains queue → sends to browser
  WebSocket Handler → receives speed_update messages → updates shared state

Run with:
  uvicorn main:app --host 0.0.0.0 --port 8000 --reload
"""

import asyncio
import base64
import json
import os
import queue
import threading
import time
from contextlib import asynccontextmanager

import cv2
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

# ── DRISHTI Module Imports ───────────────────────────────────────────────────
from core.detector    import DrishtiDetector
from core.tracker     import ByteStyleTracker
from core.trajectory  import TrajectoryEngine
from core.visibility  import VisibilityEstimator
from core.risk_engine import RiskEngine
from utils.drawing    import DrawingEngine
from utils.config     import (
    VIDEO_SOURCE, FRAME_SKIP,
    OUTPUT_WIDTH, OUTPUT_HEIGHT,
    JPEG_QUALITY, STREAM_INTERVAL,
)


# ── Shared Application State ─────────────────────────────────────────────────

class AppState:
    """Thread-safe shared state between the video thread and WebSocket handler."""

    def __init__(self):
        self.speed_kmh: float = 40.0     # Default speed (driver-controlled via slider)
        self.running:   bool  = False
        self.requested_video: str | None = None
        self.current_video: str = str(VIDEO_SOURCE)
        self.lock = threading.Lock()

    def set_speed(self, speed: float):
        with self.lock:
            self.speed_kmh = max(0.0, min(200.0, float(speed)))

    def get_speed(self) -> float:
        with self.lock:
            return self.speed_kmh

    def request_video_switch(self, new_source: str):
        with self.lock:
            self.requested_video = str(new_source)

    def get_and_clear_requested_video(self) -> str | None:
        with self.lock:
            val = self.requested_video
            self.requested_video = None
            if val:
                self.current_video = val
            return val


app_state = AppState()

# Bounded queue: max 2 items keeps latency low — drops old frames if frontend is slow
frame_queue: queue.Queue = queue.Queue(maxsize=2)


# ── Video Processing Thread ──────────────────────────────────────────────────

def video_processing_thread():
    """
    Runs the full DRISHTI pipeline in a background thread:
    VideoCapture → Detect → Track → Trajectory → Visibility → Risk → Draw → Queue

    This is kept separate from the async FastAPI event loop so OpenCV's
    blocking I/O doesn't stall WebSocket message handling.
    """
    print("[Pipeline] Initializing modules…")

    # Module initialization
    detector   = DrishtiDetector()
    tracker    = ByteStyleTracker()
    trajectory = TrajectoryEngine(frame_width=OUTPUT_WIDTH, frame_height=OUTPUT_HEIGHT)
    visibility = VisibilityEstimator()
    risk       = RiskEngine()
    drawing    = DrawingEngine(frame_width=OUTPUT_WIDTH, frame_height=OUTPUT_HEIGHT)

    # ── Open Video Source ────────────────────────────────────────────
    source = VIDEO_SOURCE
    if not os.path.exists(str(source)):
        print(f"[Pipeline] Video file not found: {source}")
        print("[Pipeline] Falling back to webcam (index 0)")
        source = 0

    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print("[Pipeline] ERROR: Could not open video source.")
        return

    src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    print(f"[Pipeline] Source: {src_w}×{src_h} @ {src_fps:.1f} FPS")

    # Effective detection FPS (after frame skipping)
    eff_fps = src_fps / FRAME_SKIP
    trajectory.detection_fps = eff_fps

    frame_idx    = 0
    fps_timer    = time.time()
    fps_counter  = 0
    current_fps  = 0.0

    app_state.running = True
    print("[Pipeline] Starting frame loop…")

    while app_state.running:
        # ── Check for Dynamic Video Switching (Demo Feature) ────────
        switch_target = app_state.get_and_clear_requested_video()
        if switch_target and os.path.exists(switch_target):
            print(f"[Pipeline] Switching live stream source to: {switch_target}")
            cap.release()
            cap = cv2.VideoCapture(switch_target)
            tracker.reset()
            frame_idx = 0
            continue

        ret, frame = cap.read()

        # Loop video on end-of-file
        if not ret or frame is None:
            print("[Pipeline] Video ended or read error — looping cleanly.")
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            tracker.reset()   # Clear tracks on loop to avoid ghost IDs
            continue

        frame_idx += 1

        # ── Frame Skipping (CPU budget control) ─────────────────────
        if frame_idx % FRAME_SKIP != 0:
            continue

        # ── Pipeline ─────────────────────────────────────────────────
        try:
            # 1. Object Detection
            detections = detector.detect(frame)

            # 2. Multi-Object Tracking
            tracks = tracker.update(detections)

            # 3. Trajectory Prediction
            trajectory_data = trajectory.predict(tracks)

            # 4. Visibility Estimation (cached, cheap)
            vis = visibility.estimate(frame)

            # 5. Risk Assessment
            speed = app_state.get_speed()
            risk_data = risk.calculate(tracks, trajectory_data, vis, speed)

            # 6. Draw Overlays
            annotated = drawing.draw_frame(frame, tracks, trajectory_data, risk_data)

            # 7. Encode to JPEG → Base64
            encode_params = [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY]
            _, buffer = cv2.imencode(".jpg", annotated, encode_params)
            frame_b64 = base64.b64encode(buffer).decode("utf-8")

            # 8. Build payload
            payload = _build_payload(frame_b64, tracks, trajectory_data, risk_data, current_fps)

            # 9. Push to queue (non-blocking — drop if full to stay real-time)
            try:
                frame_queue.put_nowait(payload)
            except queue.Full:
                try:
                    frame_queue.get_nowait()   # discard oldest
                    frame_queue.put_nowait(payload)
                except queue.Empty:
                    pass

        except Exception as e:
            print(f"[Pipeline] Frame processing error: {e}")
            continue

        # ── FPS Tracking ─────────────────────────────────────────────
        fps_counter += 1
        elapsed = time.time() - fps_timer
        if elapsed >= 2.0:
            current_fps = fps_counter / elapsed
            fps_counter = 0
            fps_timer   = time.time()

    cap.release()
    print("[Pipeline] Thread stopped.")


def _build_payload(
    frame_b64: str,
    tracks: list,
    trajectory_data: dict,
    risk_data: dict,
    fps: float,
) -> dict:
    """Assemble the structured enterprise JSON payload sent to the frontend over WebSocket."""

    entities = []
    time_steps = [0.5, 1.0, 1.5, 2.0]
    for track in tracks:
        traj = trajectory_data.get(track.id, {})
        pred_coords = traj.get("predicted", [])
        vel_px = traj.get("velocity_px_sec", (0.0, 0.0))

        path_forecast = []
        for idx, (px, py) in enumerate(pred_coords):
            t_step = time_steps[idx] if idx < len(time_steps) else round((idx+1)*0.5, 1)
            path_forecast.append({"time_sec": t_step, "x": round(px, 1), "y": round(py, 1)})

        entities.append({
            "id":                   track.id,
            "class":                track.class_name,
            "confidence":           round(track.confidence, 2),
            "bbox":                 [round(v) for v in track.bbox],
            "current_position":     {"x": round(track.get_center()[0], 1), "y": round(track.get_center()[1], 1)},
            "velocity_vector":      {"vx": round(vel_px[0], 2), "vy": round(vel_px[1], 2)},
            "interaction":          traj.get("interaction_type", "diverging"),
            "time_to_collision_sec": traj.get("ttc_sec"),
            "trajectory_forecast":  path_forecast,
            "risk_score":           next(
                (e["score"] for e in risk_data.get("entity_risks", []) if e["track_id"] == track.id),
                0,
            ),
        })

    driver_decision = {
        "action":                   risk_data.get("recommendation", "SAFE"),
        "severity_level":           risk_data.get("level", "SAFE"),
        "risk_score_percent":       risk_data.get("score", 0),
        "environmental_visibility": risk_data.get("visibility", "Clear"),
        "vehicle_speed_kmh":        risk_data.get("speed", 0),
        "explainable_reasoning":    risk_data.get("reasoning", "No hazards detected."),
    }

    return {
        "type":             "frame",
        "frame":            frame_b64,
        "entities":         entities,
        "risk":             risk_data,
        "driver_decision":  driver_decision,
        "fps":              round(fps, 1),
    }



# ── FastAPI App Lifecycle ────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start video thread on startup, stop on shutdown."""
    thread = threading.Thread(target=video_processing_thread, daemon=True)
    thread.start()
    print("[Server] Video pipeline thread started.")
    yield
    app_state.running = False
    print("[Server] Shutdown complete.")


app = FastAPI(title="DRISHTI Backend", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],         # Dev mode — restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── WebSocket Endpoint ───────────────────────────────────────────────────────

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    Primary WebSocket connection for the React dashboard.

    Sends: JSON frame payloads (annotated frame + telemetry)
    Receives: { type: "speed_update", speed: 60 }
    """
    await websocket.accept()
    print("[WebSocket] Client connected.")
    loop = asyncio.get_event_loop()

    # ── Receive task (speed updates from UI slider) ──────────────────
    async def receive_loop():
        while True:
            try:
                raw = await websocket.receive_text()
                msg = json.loads(raw)
                if msg.get("type") == "speed_update":
                    app_state.set_speed(msg.get("speed", 40))
                elif msg.get("type") == "switch_video":
                    target = msg.get("source", "Sample2.mp4")
                    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
                    full_path = os.path.join(root_dir, target)
                    if os.path.exists(full_path):
                        app_state.request_video_switch(full_path)
            except WebSocketDisconnect:
                break
            except Exception as e:
                print(f"[WebSocket] Receive loop error: {e}")
                break   # Malformed message — ignore

    receive_task = asyncio.create_task(receive_loop())

    # ── Send task (stream frames to browser) ────────────────────────
    try:
        while True:
            # Retrieve the latest processed frame from the queue.
            # run_in_executor prevents the blocking get() from stalling the event loop.
            payload = await loop.run_in_executor(None, _get_frame_blocking)

            if payload is not None:
                await websocket.send_json(payload)

            # Small sleep to yield control — throttle to STREAM_INTERVAL
            await asyncio.sleep(STREAM_INTERVAL)

    except WebSocketDisconnect:
        print("[WebSocket] Client disconnected.")
    except Exception as e:
        print(f"[WebSocket] Error: {e}")
    finally:
        receive_task.cancel()


def _get_frame_blocking():
    """Blocking frame retrieval (runs in thread pool executor)."""
    try:
        return frame_queue.get(timeout=0.1)
    except queue.Empty:
        return None


# ── Dynamic Video Source Switching Endpoint (Demo Assistant) ────────────────

@app.post("/api/switch-video")
async def switch_video_endpoint(source: str = "Sample2.mp4"):
    """
    Instantly switch the video being analyzed and streamed without restarting the server.
    Accepts filenames like 'sample.mp4' or 'Sample2.mp4' located in root directory.
    """
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    full_path = os.path.join(root_dir, source)
    if not os.path.exists(full_path):
        # Fallback check inside backend or assets
        if os.path.exists(source):
            full_path = os.path.abspath(source)
        else:
            return {"status": "error", "message": f"Video source '{source}' not found at '{full_path}'"}

    app_state.request_video_switch(full_path)
    return {"status": "success", "active_source": source, "path": full_path}


# ── Health Check ─────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {
        "status": "online",
        "speed_kmh": app_state.get_speed(),
        "active_video": os.path.basename(app_state.current_video),
        "queue_size": frame_queue.qsize(),
    }

