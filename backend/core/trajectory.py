"""
DRISHTI — Trajectory Prediction Engine

Implements explainable physics-based kinematic trajectory forecasting.

Formula: P(t) = P₀ + V × t

where:
  P₀ = current position (from Kalman-smoothed track center)
  V  = velocity vector (pixels/second, derived from Kalman state)
  t  = future time in seconds

No deep learning — every prediction is fully traceable to observable physics.
"""

import numpy as np
from utils.config import (
    CORRIDOR_FRACTION, TRAJECTORY_TIME_STEPS,
    VELOCITY_SMOOTH_FRAMES, TRAJECTORY_FACTORS,
    OUTPUT_WIDTH, OUTPUT_HEIGHT,
)


class TrajectoryEngine:
    """
    Predicts future positions for all tracked objects and classifies
    whether their trajectory will intersect the vehicle's forward path.
    """

    def __init__(
        self,
        frame_width: int  = OUTPUT_WIDTH,
        frame_height: int = OUTPUT_HEIGHT,
        detection_fps: float = 15.0,   # effective FPS after frame skipping
    ):
        self.frame_width   = frame_width
        self.frame_height  = frame_height
        self.detection_fps = detection_fps

        # Vehicle forward path corridor (center strip of frame)
        self.corridor_left  = frame_width * (0.5 - CORRIDOR_FRACTION / 2)
        self.corridor_right = frame_width * (0.5 + CORRIDOR_FRACTION / 2)

    def predict(self, tracks: list) -> dict:
        """
        Run trajectory prediction for all tracks.

        Args:
            tracks: list of confirmed KalmanTrack objects

        Returns:
            dict keyed by track.id:
            {
                track_id: {
                    "current":          (cx, cy),
                    "velocity_px_sec":  (vx_per_sec, vy_per_sec),
                    "predicted":        [(x,y), ...],   # one per time step
                    "interaction_type": "direct" | "near" | "diverging",
                    "trajectory_factor": float,
                }
            }
        """
        results = {}

        for track in tracks:
            cx, cy   = track.get_center()
            vx_frame, vy_frame = track.get_velocity()  # pixels/frame

            # Convert velocity from pixels/frame → pixels/second
            vx = vx_frame * self.detection_fps
            vy = vy_frame * self.detection_fps

            # Optionally smooth velocity from position history
            vx, vy = self._smooth_velocity(track, vx, vy)

            # Project forward at each time step: P(t) = P₀ + V·t
            predicted = []
            for t in TRAJECTORY_TIME_STEPS:
                px = cx + vx * t
                py = cy + vy * t
                predicted.append((float(px), float(py)))

            # Classify interaction with vehicle path
            interaction, factor = self._classify_interaction(
                cx, vx, vy, predicted
            )

            ttc = track.estimate_time_to_collision(self.detection_fps)
            results[track.id] = {
                "current":           (float(cx), float(cy)),
                "velocity_px_sec":   (float(vx), float(vy)),
                "predicted":         predicted,
                "interaction_type":  interaction,
                "trajectory_factor": factor,
                "ttc_sec":           ttc if ttc != float('inf') else None,
            }

        return results

    # ── Interaction Classification ────────────────────────────────────

    def _classify_interaction(
        self,
        cx: float,
        vx: float,
        vy: float,
        predicted: list[tuple],
    ) -> tuple[str, float]:
        """
        Determine if this object is on a collision course with the vehicle.

        Three states:
        - "direct":    Currently in the vehicle's forward corridor
        - "near":      Predicted path will enter the corridor within 2 seconds
        - "diverging": Moving away / no path crossing expected
        """
        # Case 1 — Object currently in the vehicle path corridor
        if self.corridor_left <= cx <= self.corridor_right:
            return "direct", TRAJECTORY_FACTORS["direct"]

        # Case 2 — Any predicted position enters the corridor
        for px, py in predicted:
            if self.corridor_left <= px <= self.corridor_right:
                return "near", TRAJECTORY_FACTORS["near"]

        # Case 3 — Moving toward the corridor but not yet in predicted range
        moving_right = vx > 2.0 and cx < self.corridor_left
        moving_left  = vx < -2.0 and cx > self.corridor_right
        if moving_right or moving_left:
            return "near", TRAJECTORY_FACTORS["near"] * 0.7  # lower near factor

        # Default — diverging or static
        return "diverging", TRAJECTORY_FACTORS["diverging"]

    # ── Velocity Smoothing ────────────────────────────────────────────

    def _smooth_velocity(
        self,
        track,
        kf_vx: float,
        kf_vy: float,
    ) -> tuple[float, float]:
        """
        Smooth velocity by averaging over recent position history.
        Falls back to Kalman velocity if history is too short.
        """
        history = track.position_history
        n = min(len(history), VELOCITY_SMOOTH_FRAMES)

        if n < 2:
            return kf_vx, kf_vy

        # Average velocity over last n positions
        dx_sum, dy_sum = 0.0, 0.0
        for i in range(len(history) - n, len(history) - 1):
            dx_sum += history[i + 1][0] - history[i][0]
            dy_sum += history[i + 1][1] - history[i][1]

        steps = n - 1
        avg_vx_frame = dx_sum / steps
        avg_vy_frame = dy_sum / steps

        # Convert from pixels/frame → pixels/second
        avg_vx = avg_vx_frame * self.detection_fps
        avg_vy = avg_vy_frame * self.detection_fps

        # Blend: 60% smoothed history, 40% Kalman
        return (
            0.6 * avg_vx + 0.4 * kf_vx,
            0.6 * avg_vy + 0.4 * kf_vy,
        )
