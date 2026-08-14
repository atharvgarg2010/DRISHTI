"""
DRISHTI — OpenCV Drawing / Overlay Engine

Renders all visual annotations directly onto the video frame:
- Bounding boxes (color-coded by risk level)
- Object labels (class + tracking ID + confidence)
- Trajectory history lines (green fade)
- Predicted path lines (amber/red)
- Vehicle forward corridor (subtle blue overlay)
- Frame-level risk indicator (top-left badge)

All drawing happens on the backend so the frontend only needs to
display the annotated JPEG — no frontend canvas math required.
"""

import cv2
import numpy as np
from utils.config import CORRIDOR_FRACTION, OUTPUT_WIDTH, OUTPUT_HEIGHT


# ── Color Palette (BGR for OpenCV) ───────────────────────────────────────────

class Colors:
    SAFE        = (52,  211, 153)   # Emerald green
    CAUTION     = (36,  191, 251)   # Amber  (note: BGR order)
    HIGH_RISK   = (68,   68, 239)   # Red    (BGR)
    CORRIDOR    = (200, 100,   0)   # Blue corridor lines
    HISTORY     = (80,  200,  80)   # Soft green for trajectory history
    PREDICTED   = (0,   200, 255)   # Amber-yellow for predicted path
    WHITE       = (255, 255, 255)
    BLACK       = (0,     0,   0)
    DARK_BG     = (20,   20,  20)   # Near-black panel background

INTERACTION_COLOR = {
    "direct":    Colors.HIGH_RISK,
    "near":      Colors.CAUTION,
    "diverging": Colors.SAFE,
}

LEVEL_COLOR = {
    "HIGH_RISK": Colors.HIGH_RISK,
    "CAUTION":   Colors.CAUTION,
    "SAFE":      Colors.SAFE,
}


class DrawingEngine:
    """
    Stateless drawing utility.
    Call draw_frame() once per processed frame.
    """

    def __init__(
        self,
        frame_width: int  = OUTPUT_WIDTH,
        frame_height: int = OUTPUT_HEIGHT,
    ):
        self.fw = frame_width
        self.fh = frame_height
        self.corridor_left  = int(frame_width * (0.5 - CORRIDOR_FRACTION / 2))
        self.corridor_right = int(frame_width * (0.5 + CORRIDOR_FRACTION / 2))

    def draw_frame(
        self,
        frame: np.ndarray,
        tracks: list,
        trajectory_data: dict,
        risk_data: dict,
    ) -> np.ndarray:
        """
        Annotate a frame with all DRISHTI overlays.

        Args:
            frame:           Original BGR frame (will be copied internally)
            tracks:          Confirmed KalmanTrack list
            trajectory_data: Output from TrajectoryEngine.predict()
            risk_data:       Output from RiskEngine.calculate()

        Returns:
            Annotated BGR frame ready for JPEG encoding.
        """
        out = frame.copy()

        # Resize to output resolution if needed
        h, w = out.shape[:2]
        if (w, h) != (self.fw, self.fh):
            out = cv2.resize(out, (self.fw, self.fh))

        # 1. Vehicle corridor (subtle background guide lines)
        self._draw_corridor(out)

        # 2. Per-object overlays
        for track in tracks:
            traj        = trajectory_data.get(track.id, {})
            interaction = traj.get("interaction_type", "diverging")
            color       = INTERACTION_COLOR.get(interaction, Colors.SAFE)

            self._draw_bbox(out, track, color, interaction)
            self._draw_history(out, track)
            if traj.get("predicted"):
                self._draw_predicted_path(out, traj["current"], traj["predicted"], color)

        # 3. Risk HUD badge (top-left)
        self._draw_risk_badge(out, risk_data)

        return out

    # ── Corridor ─────────────────────────────────────────────────────────────

    def _draw_corridor(self, frame: np.ndarray):
        """Draw faint blue vehicle-path corridor."""
        overlay = frame.copy()
        cv2.rectangle(
            overlay,
            (self.corridor_left, 0),
            (self.corridor_right, self.fh),
            Colors.CORRIDOR, -1,
        )
        cv2.addWeighted(overlay, 0.07, frame, 0.93, 0, frame)

        # Dashed boundary lines
        cv2.line(frame, (self.corridor_left, 0),  (self.corridor_left,  self.fh), Colors.CORRIDOR, 1)
        cv2.line(frame, (self.corridor_right, 0), (self.corridor_right, self.fh), Colors.CORRIDOR, 1)

    # ── Bounding Box + Label ─────────────────────────────────────────────────

    def _draw_bbox(
        self,
        frame: np.ndarray,
        track,
        color: tuple,
        interaction: str,
    ):
        x1, y1, x2, y2 = [int(v) for v in track.bbox]

        # Clamp to frame bounds
        x1 = max(0, x1); y1 = max(0, y1)
        x2 = min(self.fw - 1, x2); y2 = min(self.fh - 1, y2)

        # Bounding box
        thickness = 3 if interaction == "direct" else 2
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, thickness)

        # Label text: "#ID  class  conf%"
        label = f"#{track.id} {track.class_name}  {track.confidence:.0%}"
        font_scale = 0.42
        font       = cv2.FONT_HERSHEY_SIMPLEX
        font_thick = 1

        (tw, th), baseline = cv2.getTextSize(label, font, font_scale, font_thick)

        # Label background panel
        pad = 3
        lx1 = x1
        ly1 = max(0, y1 - th - 2 * pad)
        lx2 = min(self.fw - 1, x1 + tw + 2 * pad)
        ly2 = y1

        cv2.rectangle(frame, (lx1, ly1), (lx2, ly2), color, -1)
        cv2.putText(
            frame, label,
            (lx1 + pad, ly2 - pad),
            font, font_scale, Colors.BLACK, font_thick, cv2.LINE_AA,
        )

    # ── Trajectory History (where it has been) ───────────────────────────────

    def _draw_history(self, frame: np.ndarray, track):
        """
        Draw the object's recent movement trail as a fading green line.
        Older positions are thinner and more transparent.
        """
        history = track.position_history
        if len(history) < 2:
            return

        for i in range(1, len(history)):
            alpha     = i / len(history)        # 0.0 (oldest) → 1.0 (newest)
            thickness = max(1, int(2 * alpha))

            # Fade from dim to bright green
            g = int(120 + 135 * alpha)
            line_color = (30, g, 50)

            pt1 = (int(history[i - 1][0]), int(history[i - 1][1]))
            pt2 = (int(history[i][0]),     int(history[i][1]))

            # Clamp to frame
            pt1 = (max(0, min(self.fw-1, pt1[0])), max(0, min(self.fh-1, pt1[1])))
            pt2 = (max(0, min(self.fw-1, pt2[0])), max(0, min(self.fh-1, pt2[1])))

            cv2.line(frame, pt1, pt2, line_color, thickness, cv2.LINE_AA)

    # ── Predicted Path (where it is heading) ─────────────────────────────────

    def _draw_predicted_path(
        self,
        frame: np.ndarray,
        current: tuple,
        predicted: list[tuple],
        color: tuple,
    ):
        """
        Draw dashed predicted trajectory from current center to future positions.
        Uses the interaction color: green (safe), amber (near), red (direct).
        """
        pts = [current] + list(predicted[:3])   # current + next 1.5 seconds

        for i in range(1, len(pts)):
            pt1 = (int(pts[i - 1][0]), int(pts[i - 1][1]))
            pt2 = (int(pts[i][0]),     int(pts[i][1]))

            # Clamp
            pt1 = (max(0, min(self.fw-1, pt1[0])), max(0, min(self.fh-1, pt1[1])))
            pt2 = (max(0, min(self.fw-1, pt2[0])), max(0, min(self.fh-1, pt2[1])))

            cv2.line(frame, pt1, pt2, color, 2, cv2.LINE_AA)

        # Endpoint circle
        if predicted:
            ep = predicted[min(1, len(predicted)-1)]
            ep_clamped = (
                max(5, min(self.fw-5, int(ep[0]))),
                max(5, min(self.fh-5, int(ep[1]))),
            )
            cv2.circle(frame, ep_clamped, 5, color, -1)
            cv2.circle(frame, ep_clamped, 5, Colors.WHITE, 1)

    # ── Risk HUD Badge ───────────────────────────────────────────────────────

    def _draw_risk_badge(self, frame: np.ndarray, risk_data: dict):
        """
        Top-left on-frame risk indicator showing score and level.
        Quick visual confirmation the system is active for demo judges.
        """
        score = risk_data.get("score", 0)
        level = risk_data.get("level", "SAFE")
        color = LEVEL_COLOR.get(level, Colors.SAFE)

        # Badge background
        cv2.rectangle(frame, (8, 8), (170, 48), Colors.DARK_BG, -1)
        cv2.rectangle(frame, (8, 8), (170, 48), color, 2)

        label = f"RISK  {score:3d}%"
        cv2.putText(
            frame, label, (16, 36),
            cv2.FONT_HERSHEY_SIMPLEX, 0.65, color, 2, cv2.LINE_AA,
        )
