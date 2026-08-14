"""
DRISHTI — Streamlit Prototype Frontend
========================================
A rapid-prototyping interface for the DRISHTI road-safety AI pipeline.

Modes:
  1. Video Upload  — Upload any dashcam/road video and analyze it frame-by-frame
  2. Live View     — Use webcam for real-time on-device analysis

Run with:
  cd streamlit_prototype
  streamlit run app.py
"""

import sys
import os
import time
import tempfile
import base64
import threading
import queue

import cv2
import numpy as np
import streamlit as st

# ── Add backend to Python path ───────────────────────────────────────────────
# Resolve absolute backend path so imports always work regardless of CWD
BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
ROOT_DIR    = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

# We must NOT os.chdir() here — Streamlit needs to stay in its own directory.
# Instead we monkey-patch the config so VIDEO_SOURCE resolves from ROOT_DIR.
os.environ.setdefault("DRISHTI_ROOT", ROOT_DIR)

from core.detector    import DrishtiDetector
from core.tracker     import ByteStyleTracker
from core.trajectory  import TrajectoryEngine
from core.visibility  import VisibilityEstimator
from core.risk_engine import RiskEngine
from utils.drawing    import DrawingEngine
from utils.config     import OUTPUT_WIDTH, OUTPUT_HEIGHT, JPEG_QUALITY, FRAME_SKIP


# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="DRISHTI — Road Safety AI",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global Theme ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #0a0e1a 0%, #0d1224 50%, #0a1628 100%);
    min-height: 100vh;
}

/* ── Header ── */
.drishti-header {
    text-align: center;
    padding: 1.5rem 0 1rem 0;
    background: linear-gradient(135deg, rgba(99,179,237,0.08) 0%, rgba(159,122,234,0.08) 100%);
    border-radius: 16px;
    border: 1px solid rgba(99,179,237,0.15);
    margin-bottom: 1.5rem;
}

.drishti-title {
    font-size: 2.8rem;
    font-weight: 700;
    background: linear-gradient(135deg, #63b3ed, #9f7aea, #ed64a6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    letter-spacing: -1px;
}

.drishti-subtitle {
    color: #718096;
    font-size: 0.9rem;
    margin-top: 0.3rem;
    letter-spacing: 2px;
    text-transform: uppercase;
}

/* ── Risk Badge ── */
.risk-badge {
    display: inline-block;
    padding: 0.6rem 1.4rem;
    border-radius: 50px;
    font-weight: 700;
    font-size: 1.1rem;
    letter-spacing: 1px;
    text-align: center;
    width: 100%;
}

.risk-safe {
    background: linear-gradient(135deg, #1a4731, #22543d);
    color: #68d391;
    border: 1px solid #276749;
    box-shadow: 0 0 20px rgba(104,211,145,0.2);
}

.risk-caution {
    background: linear-gradient(135deg, #4a3428, #5d4037);
    color: #f6ad55;
    border: 1px solid #c05621;
    box-shadow: 0 0 20px rgba(246,173,85,0.2);
}

.risk-high {
    background: linear-gradient(135deg, #4a1942, #521b41);
    color: #fc8181;
    border: 1px solid #c53030;
    box-shadow: 0 0 25px rgba(252,129,129,0.35);
    animation: pulse-risk 1.5s ease-in-out infinite;
}

@keyframes pulse-risk {
    0%, 100% { box-shadow: 0 0 25px rgba(252,129,129,0.35); }
    50%       { box-shadow: 0 0 40px rgba(252,129,129,0.65); }
}

/* ── Metric Cards ── */
.metric-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 1rem;
    text-align: center;
    transition: border-color 0.2s;
}

.metric-card:hover {
    border-color: rgba(99,179,237,0.3);
}

.metric-value {
    font-size: 2rem;
    font-weight: 700;
    color: #63b3ed;
    font-family: 'JetBrains Mono', monospace;
}

.metric-label {
    color: #718096;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-top: 0.2rem;
}

/* ── Entity Cards ── */
.entity-card {
    background: rgba(255,255,255,0.04);
    border-left: 3px solid #63b3ed;
    border-radius: 0 8px 8px 0;
    padding: 0.6rem 1rem;
    margin-bottom: 0.5rem;
    font-size: 0.85rem;
}

.entity-high { border-left-color: #fc8181; }
.entity-caution { border-left-color: #f6ad55; }
.entity-safe { border-left-color: #68d391; }

/* ── Reasoning Box ── */
.reasoning-box {
    background: rgba(99,179,237,0.06);
    border: 1px solid rgba(99,179,237,0.2);
    border-radius: 10px;
    padding: 1rem;
    font-size: 0.88rem;
    color: #bee3f8;
    line-height: 1.6;
    font-style: italic;
}

/* ── Progress Bar ── */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #63b3ed, #9f7aea) !important;
    border-radius: 4px !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: rgba(10,14,26,0.95);
    border-right: 1px solid rgba(255,255,255,0.06);
}

/* ── Video frame container ── */
.stImage > img {
    border-radius: 12px;
    border: 1px solid rgba(99,179,237,0.2);
}

/* ── Status indicator ── */
.status-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    margin-right: 6px;
    animation: blink 1.2s ease-in-out infinite;
}

.status-live { background: #68d391; }
.status-idle { background: #718096; animation: none; }

@keyframes blink {
    0%, 100% { opacity: 1; }
    50%       { opacity: 0.3; }
}
</style>
""", unsafe_allow_html=True)


# ── Pipeline Cache (load once per session) ────────────────────────────────────
@st.cache_resource(show_spinner="Loading DRISHTI AI pipeline…")
def load_pipeline():
    """Initialize all DRISHTI modules once and cache them for the session."""
    # NOTE: Do NOT os.chdir() here — it breaks Streamlit file serving.
    # BACKEND_DIR is already in sys.path; YOLO model is resolved relative to backend dir.
    import importlib, utils.config as cfg
    # Override YOLO_MODEL path to be absolute so it works from any CWD
    cfg.YOLO_MODEL = os.path.join(BACKEND_DIR, "yolov8n.pt")
    detector   = DrishtiDetector()
    tracker    = ByteStyleTracker()
    trajectory = TrajectoryEngine(frame_width=OUTPUT_WIDTH, frame_height=OUTPUT_HEIGHT)
    visibility = VisibilityEstimator()
    risk       = RiskEngine()
    drawing    = DrawingEngine(frame_width=OUTPUT_WIDTH, frame_height=OUTPUT_HEIGHT)
    return detector, tracker, trajectory, visibility, risk, drawing


def process_frame(frame, detector, tracker, trajectory, visibility, risk, drawing, speed_kmh):
    """Run the full DRISHTI pipeline on a single frame and return annotated frame + data."""
    try:
        detections      = detector.detect(frame)
        tracks          = tracker.update(detections)
        trajectory_data = trajectory.predict(tracks)
        vis             = visibility.estimate(frame)
        risk_data       = risk.calculate(tracks, trajectory_data, vis, speed_kmh)
        annotated       = drawing.draw_frame(frame, tracks, trajectory_data, risk_data)
        return annotated, risk_data, tracks, trajectory_data
    except Exception as e:
        return frame, {}, [], {}


def risk_badge_html(level, score, recommendation):
    css_class = {
        "SAFE":      "risk-safe",
        "CAUTION":   "risk-caution",
        "HIGH_RISK": "risk-high",
    }.get(level, "risk-safe")

    icons = {"SAFE": "✅", "CAUTION": "⚠️", "HIGH_RISK": "🚨"}
    icon = icons.get(level, "✅")
    return f"""
    <div class="risk-badge {css_class}">
        {icon} &nbsp; {recommendation} &nbsp; · &nbsp; Risk: {score}%
    </div>
    """


def render_telemetry(risk_data, tracks, fps=0.0):
    """Render the telemetry panel (risk badge, metrics, entity list, reasoning)."""
    level          = risk_data.get("level", "SAFE")
    score          = risk_data.get("score", 0)
    recommendation = risk_data.get("recommendation", "SAFE")
    reasoning      = risk_data.get("reasoning", "No hazards detected.")
    visibility     = risk_data.get("visibility", "Clear")
    speed          = risk_data.get("speed", 0)
    entity_risks   = risk_data.get("entity_risks", [])

    # Risk badge
    st.markdown(risk_badge_html(level, score, recommendation), unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{score}</div>
            <div class="metric-label">Risk Score</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{len(tracks)}</div>
            <div class="metric-label">Objects</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        vis_color = {"Clear": "#68d391", "Moderate": "#f6ad55", "Low": "#fc8181"}.get(visibility, "#63b3ed")
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color:{vis_color}; font-size:1.2rem;">{visibility}</div>
            <div class="metric-label">Visibility</div>
        </div>""", unsafe_allow_html=True)
    with col4:
        fps_str = f"{fps:.1f}" if fps > 0 else "—"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{fps_str}</div>
            <div class="metric-label">FPS</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Risk progress bar
    st.markdown("**Risk Score**")
    st.progress(min(score / 100.0, 1.0))

    # Reasoning
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("**AI Reasoning**")
    st.markdown(f'<div class="reasoning-box">💬 {reasoning}</div>', unsafe_allow_html=True)

    # Entity list
    if entity_risks:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("**Detected Objects**")
        for e in sorted(entity_risks, key=lambda x: x["score"], reverse=True):
            e_score = e["score"]
            if e_score >= 70:
                css = "entity-high"
                badge = "🔴"
            elif e_score >= 30:
                css = "entity-caution"
                badge = "🟡"
            else:
                css = "entity-safe"
                badge = "🟢"

            ttc_txt = f" · TTC: {e['ttc_sec']}s" if e.get("ttc_sec") else ""
            st.markdown(f"""
            <div class="entity-card {css}">
                {badge} <b>{e['class'].title()}</b> — Risk: {e_score}%
                &nbsp;|&nbsp; {e['interaction'].upper()}{ttc_txt}
                &nbsp;|&nbsp; Conf: {int(e['confidence']*100)}%
            </div>
            """, unsafe_allow_html=True)


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="drishti-header">
    <div class="drishti-title">🚗 DRISHTI</div>
    <div class="drishti-subtitle">Intelligent Road Safety — AI Prototype Dashboard</div>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    st.markdown("---")

    mode = st.radio(
        "**Mode**",
        ["📁 Video Upload", "📷 Live Webcam"],
        index=0,
    )

    st.markdown("---")
    st.markdown("### 🚘 Vehicle Speed")
    speed_kmh = st.slider(
        "Speed (km/h)", min_value=0, max_value=120, value=40, step=5,
        help="Simulates vehicle speed for risk scoring"
    )

    st.markdown("---")
    st.markdown("### 🎛️ Pipeline Settings")
    frame_skip = st.slider("Process every Nth frame", 1, 6, FRAME_SKIP,
                           help="Higher = faster but less smooth")

    st.markdown("---")
    st.markdown("""
    <div style="color:#4a5568; font-size:0.78rem; text-align:center; padding:0.5rem;">
        DRISHTI v1.0 · Prototype<br>
        AI Pipeline: YOLOv8n + ByteTrack<br>
        Risk Engine: Rule-Based + TTC
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# MODE 1: VIDEO UPLOAD
# ══════════════════════════════════════════════════════════════════════════════
if mode == "📁 Video Upload":
    st.markdown("## 📁 Video Upload Mode")
    st.markdown("Upload a dashcam or road video to analyze it with the DRISHTI AI pipeline.")

    # Sample videos quick-load
    st.markdown("**Quick Load Sample Videos:**")
    qcol1, qcol2, qcol3 = st.columns([1, 1, 3])
    with qcol1:
        load_s1 = st.button("🎬 Sample 1", use_container_width=True)
    with qcol2:
        load_s2 = st.button("🎬 Sample 2", use_container_width=True)

    uploaded_file = st.file_uploader(
        "Or upload your own video",
        type=["mp4", "avi", "mov", "mkv"],
        help="MP4, AVI, MOV, or MKV format"
    )

    # Determine video path
    video_path = None

    if load_s1:
        p = os.path.join(os.path.dirname(__file__), "..", "sample.mp4")
        if os.path.exists(p):
            st.session_state["quick_video"] = os.path.abspath(p)
        else:
            st.warning("sample.mp4 not found in project root.")

    if load_s2:
        p = os.path.join(os.path.dirname(__file__), "..", "Sample2.mp4")
        if os.path.exists(p):
            st.session_state["quick_video"] = os.path.abspath(p)
        else:
            st.warning("Sample2.mp4 not found in project root.")

    if uploaded_file is not None:
        # Save uploaded file to a temp location
        suffix = os.path.splitext(uploaded_file.name)[1]
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
        tmp.write(uploaded_file.read())
        tmp.flush()
        video_path = tmp.name
        st.session_state["quick_video"] = None   # clear quick load
    elif "quick_video" in st.session_state and st.session_state["quick_video"]:
        video_path = st.session_state["quick_video"]

    if video_path and os.path.exists(video_path):
        st.success(f"✅ Video loaded: `{os.path.basename(video_path)}`")

        # Video info
        probe = cv2.VideoCapture(video_path)
        total_frames = int(probe.get(cv2.CAP_PROP_FRAME_COUNT))
        src_fps      = probe.get(cv2.CAP_PROP_FPS) or 30.0
        duration     = total_frames / src_fps
        w = int(probe.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(probe.get(cv2.CAP_PROP_FRAME_HEIGHT))
        probe.release()

        info_cols = st.columns(4)
        info_cols[0].metric("Duration", f"{duration:.1f}s")
        info_cols[1].metric("Resolution", f"{w}×{h}")
        info_cols[2].metric("Source FPS", f"{src_fps:.0f}")
        info_cols[3].metric("Total Frames", f"{total_frames}")

        st.markdown("---")

        # Analysis controls
        ctrl1, ctrl2, ctrl3 = st.columns([1, 1, 2])
        with ctrl1:
            start_btn = st.button("▶️ Analyze Video", type="primary", use_container_width=True)
        with ctrl2:
            stop_btn = st.button("⏹️ Stop", use_container_width=True)

        if stop_btn:
            st.session_state["analyzing"] = False

        if start_btn:
            st.session_state["analyzing"] = True

        if st.session_state.get("analyzing", False):
            # Load pipeline
            detector, tracker, trajectory, visibility, risk, drawing = load_pipeline()
            tracker.reset()

            st.markdown("---")
            main_col, tele_col = st.columns([3, 2])

            with main_col:
                st.markdown("**📹 Annotated Feed**")
                frame_placeholder = st.empty()

            with tele_col:
                st.markdown("**📊 Telemetry**")
                tele_placeholder = st.empty()

            # Progress
            progress_bar = st.progress(0.0)
            status_txt   = st.empty()

            cap = cv2.VideoCapture(video_path)
            frame_idx    = 0
            processed    = 0
            fps_timer    = time.time()
            fps_counter  = 0
            current_fps  = 0.0

            while st.session_state.get("analyzing", True):
                ret, frame = cap.read()
                if not ret:
                    st.session_state["analyzing"] = False
                    st.success("✅ Analysis complete!")
                    break

                frame_idx += 1
                progress = frame_idx / max(total_frames, 1)
                progress_bar.progress(min(progress, 1.0))

                if frame_idx % frame_skip != 0:
                    continue

                processed += 1

                # Run pipeline
                annotated, risk_data, tracks, traj_data = process_frame(
                    frame, detector, tracker, trajectory, visibility, risk, drawing, speed_kmh
                )

                # FPS calc
                fps_counter += 1
                elapsed = time.time() - fps_timer
                if elapsed >= 2.0:
                    current_fps = fps_counter / elapsed
                    fps_counter = 0
                    fps_timer   = time.time()

                # Encode frame
                annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
                frame_placeholder.image(annotated_rgb, use_container_width=True)

                # Telemetry
                with tele_placeholder.container():
                    render_telemetry(risk_data, tracks, current_fps)

                # Status
                ts = frame_idx / src_fps
                status_txt.markdown(
                    f"<span class='status-dot status-live'></span>"
                    f"Processing frame {frame_idx}/{total_frames} &nbsp;|&nbsp; "
                    f"Video time: {ts:.1f}s &nbsp;|&nbsp; "
                    f"Speed: {speed_kmh} km/h",
                    unsafe_allow_html=True
                )

            cap.release()

    elif not video_path:
        st.info("👆 Upload a video or select a sample to get started.")


# ══════════════════════════════════════════════════════════════════════════════
# MODE 2: LIVE WEBCAM
# ══════════════════════════════════════════════════════════════════════════════
elif mode == "📷 Live Webcam":
    st.markdown("## 📷 Live Webcam Mode")
    st.markdown("Uses your device camera for real-time road safety analysis.")

    cam_col1, cam_col2 = st.columns([2, 1])

    with cam_col1:
        cam_index = st.number_input(
            "Camera Index", min_value=0, max_value=5, value=0,
            help="0 = default webcam. Try 1 or 2 if you have multiple cameras."
        )

    with cam_col2:
        st.markdown("<br>", unsafe_allow_html=True)
        test_btn = st.button("🔍 Test Camera", use_container_width=True)

    if test_btn:
        test_cap = cv2.VideoCapture(int(cam_index))
        if test_cap.isOpened():
            ret, _ = test_cap.read()
            if ret:
                st.success(f"✅ Camera {cam_index} is available!")
            else:
                st.error(f"❌ Camera {cam_index} opened but can't read frames.")
            test_cap.release()
        else:
            st.error(f"❌ Camera {cam_index} not found or in use by another application.")

    st.markdown("---")

    live_ctrl1, live_ctrl2 = st.columns([1, 1])
    with live_ctrl1:
        live_start = st.button("🔴 Start Live Analysis", type="primary", use_container_width=True)
    with live_ctrl2:
        live_stop  = st.button("⏹️ Stop", use_container_width=True, key="live_stop")

    if live_stop:
        st.session_state["live_running"] = False

    if live_start:
        st.session_state["live_running"] = True

    if st.session_state.get("live_running", False):
        detector, tracker, trajectory, visibility, risk, drawing = load_pipeline()
        tracker.reset()

        st.markdown("---")
        live_main, live_tele = st.columns([3, 2])

        with live_main:
            st.markdown(
                "<span class='status-dot status-live'></span> **Live Feed**",
                unsafe_allow_html=True
            )
            live_frame_ph = st.empty()

        with live_tele:
            st.markdown(
                "<span class='status-dot status-live'></span> **Live Telemetry**",
                unsafe_allow_html=True
            )
            live_tele_ph = st.empty()

        live_status = st.empty()

        cap = cv2.VideoCapture(int(cam_index))
        if not cap.isOpened():
            st.error(f"❌ Could not open camera {cam_index}. Is it connected?")
            st.session_state["live_running"] = False
        else:
            frame_idx   = 0
            fps_timer   = time.time()
            fps_counter = 0
            current_fps = 0.0

            while st.session_state.get("live_running", False):
                ret, frame = cap.read()
                if not ret:
                    st.warning("⚠️ Camera read failed. Retrying…")
                    time.sleep(0.1)
                    continue

                frame_idx += 1
                if frame_idx % frame_skip != 0:
                    continue

                annotated, risk_data, tracks, traj_data = process_frame(
                    frame, detector, tracker, trajectory, visibility, risk, drawing, speed_kmh
                )

                fps_counter += 1
                elapsed = time.time() - fps_timer
                if elapsed >= 2.0:
                    current_fps = fps_counter / elapsed
                    fps_counter = 0
                    fps_timer   = time.time()

                annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
                live_frame_ph.image(annotated_rgb, use_container_width=True)

                with live_tele_ph.container():
                    render_telemetry(risk_data, tracks, current_fps)

                level = risk_data.get("level", "SAFE")
                live_status.markdown(
                    f"<span class='status-dot status-live'></span>"
                    f"**LIVE** &nbsp;|&nbsp; Frame #{frame_idx} &nbsp;|&nbsp; "
                    f"Speed: {speed_kmh} km/h &nbsp;|&nbsp; Status: **{level}**",
                    unsafe_allow_html=True
                )

            cap.release()
            live_status.markdown(
                "<span class='status-dot status-idle'></span> Stream stopped.",
                unsafe_allow_html=True
            )
