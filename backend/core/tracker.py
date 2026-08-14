"""
DRISHTI — Object Tracking Module (ByteTrack-Style)

Implements a clean Python reimplementation of the ByteTrack algorithm:
- Kalman Filter for smooth bounding box state estimation
- IoU-based Hungarian matching (Stage 1: high-conf, Stage 2: low-conf)
- Track lifecycle management (birth, update, death)

We reimplemented rather than using the official ByteTrack library because
the official repo requires Cython native builds that frequently fail on Windows.
The algorithm logic is identical.
"""

import numpy as np
from scipy.optimize import linear_sum_assignment
from utils.config import (
    MAX_DISAPPEARED, IOU_THRESHOLD, MIN_HITS, MAX_HISTORY
)


class KalmanTrack:
    """
    Single object track with Kalman filter state estimation.

    State vector: [cx, cy, vx, vy]
    where (cx, cy) is the bounding box center in pixels,
    and (vx, vy) is velocity in pixels/frame.

    Measurement: [cx, cy] — the observed center from YOLO bounding box.
    """

    _id_counter = 1  # Global ID counter, incremented per new track

    def __init__(self, bbox: list, class_name: str, confidence: float):
        self.id = KalmanTrack._id_counter
        KalmanTrack._id_counter += 1

        self.class_name = class_name
        self.confidence = confidence

        # Track lifecycle counters
        self.age = 1               # Total frames this track has existed
        self.hits = 1              # Frames with successful detections
        self.time_since_update = 0 # Frames since last matched detection

        # Current bounding box (last known detection)
        self.bbox = bbox

        # ── Kalman Filter Setup ──────────────────────────────────────
        cx, cy = self._center(bbox)

        # State: [cx, cy, vx, vy]
        self.x = np.array([cx, cy, 0.0, 0.0], dtype=float)

        # State covariance — start with high uncertainty in velocity
        self.P = np.diag([50.0, 50.0, 100.0, 100.0])

        # State transition matrix (constant velocity model)
        self.F = np.array([
            [1, 0, 1, 0],
            [0, 1, 0, 1],
            [0, 0, 1, 0],
            [0, 0, 0, 1],
        ], dtype=float)

        # Measurement matrix — we observe cx, cy only
        self.H = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0],
        ], dtype=float)

        # Process noise — how much we trust the motion model
        self.Q = np.diag([2.0, 2.0, 0.5, 0.5])

        # Measurement noise — how much we trust YOLO bounding box center
        self.R = np.diag([5.0, 5.0])

        # ── Position & Height History (for trajectory and Optical Tau TTC) ──
        self.position_history: list[tuple[float, float]] = [(cx, cy)]
        self.height_history: list[float] = [float(bbox[3] - bbox[1])]

    # ── Kalman Predict ───────────────────────────────────────────────

    def predict(self):
        """
        Advance state one frame using constant-velocity model.
        Called every frame, even when no detection matches.
        """
        self.x = self.F @ self.x
        self.P = self.F @ self.P @ self.F.T + self.Q
        self.time_since_update += 1
        self.age += 1
        return self.x

    # ── Kalman Update ────────────────────────────────────────────────

    def update(self, bbox: list, confidence: float):
        """
        Correct state with a new matched detection.

        Args:
            bbox: [x1, y1, x2, y2] from YOLO detection
            confidence: detection confidence score
        """
        cx, cy = self._center(bbox)
        z = np.array([cx, cy])

        # Innovation covariance
        S = self.H @ self.P @ self.H.T + self.R
        # Kalman gain
        K = self.P @ self.H.T @ np.linalg.inv(S)

        # Update state and covariance
        self.x = self.x + K @ (z - self.H @ self.x)
        self.P = (np.eye(4) - K @ self.H) @ self.P

        self.bbox = bbox
        self.confidence = confidence
        self.hits += 1
        self.time_since_update = 0

        # Record smoothed position and bounding box height to history
        pos = (float(self.x[0]), float(self.x[1]))
        self.position_history.append(pos)
        self.height_history.append(float(bbox[3] - bbox[1]))
        if len(self.position_history) > MAX_HISTORY:
            self.position_history.pop(0)
            self.height_history.pop(0)

    # ── Accessors ────────────────────────────────────────────────────

    def get_center(self) -> tuple[float, float]:
        """Return Kalman-smoothed center position."""
        return float(self.x[0]), float(self.x[1])

    def get_velocity(self) -> tuple[float, float]:
        """Return Kalman velocity estimate in pixels/frame."""
        return float(self.x[2]), float(self.x[3])

    def estimate_time_to_collision(self, fps: float = 15.0) -> float:
        """
        Calculate 3D Time-to-Collision (TTC) purely from video using Optical Tau (τ).
        Evaluates relative bounding box expansion rate (dh/dt).
        Returns estimated TTC in seconds, or float('inf') if object distance is stable or opening.
        """
        if len(self.height_history) < 3:
            return float('inf')
        
        h_now = self.height_history[-1]
        n_frames = min(len(self.height_history), 6)
        h_old = self.height_history[-n_frames]
        dt = (n_frames - 1) / max(1.0, fps)
        dh_dt = (h_now - h_old) / max(0.01, dt)
        
        # If bounding box is expanding physically on image sensor (approaching impact)
        if dh_dt > 2.0 and h_now > 15.0:
            ttc = h_now / dh_dt
            return max(0.2, round(float(ttc), 1))
        return float('inf')

    def get_predicted_bbox(self) -> list[float]:
        """Reconstruct bounding box from current Kalman state center."""
        cx, cy = self.x[0], self.x[1]
        x1, y1, x2, y2 = self.bbox
        w, h = x2 - x1, y2 - y1
        return [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]

    def is_confirmed(self) -> bool:
        """Track is stable enough to display (seen enough times)."""
        return self.hits >= MIN_HITS

    @staticmethod
    def _center(bbox: list) -> tuple[float, float]:
        x1, y1, x2, y2 = bbox
        return (x1 + x2) / 2.0, (y1 + y2) / 2.0


# ──────────────────────────────────────────────────────────────────────────────


class ByteStyleTracker:
    """
    Multi-object tracker using ByteTrack-style two-stage IoU matching.

    Stage 1: Match high-confidence (≥0.5) detections to all active tracks.
    Stage 2: Match low-confidence (<0.5) detections to remaining lost tracks.
    This two-stage approach preserves occluded or partially-visible objects.
    """

    def __init__(self):
        self.tracks: list[KalmanTrack] = []

    def reset(self):
        """Reset tracker state (e.g., on video source change)."""
        self.tracks = []
        KalmanTrack._id_counter = 1

    def update(self, detections: list[dict]) -> list[KalmanTrack]:
        """
        Update tracker with current frame detections.

        Args:
            detections: list from detector.detect()
                [{"bbox": [...], "class": "person", "confidence": 0.87}, ...]

        Returns:
            List of confirmed KalmanTrack objects (alive + seen enough).
        """
        # ── Step 1: Predict all existing tracks forward one frame ────
        for track in self.tracks:
            track.predict()

        # ── Step 2: Split detections by confidence ──────────────────
        high_dets = [d for d in detections if d["confidence"] >= 0.50]
        low_dets  = [d for d in detections if d["confidence"] <  0.50]

        # ── Stage 1: High-confidence dets ↔ all tracks ─────────────
        matched1, unmatched_tracks1, unmatched_high = self._match(
            self.tracks, high_dets, IOU_THRESHOLD
        )

        for t_idx, d_idx in matched1:
            det = high_dets[d_idx]
            self.tracks[t_idx].update(det["bbox"], det["confidence"])

        # ── Stage 2: Low-confidence dets ↔ remaining tracks ─────────
        remaining = [self.tracks[i] for i in unmatched_tracks1]
        matched2, unmatched_tracks2, _ = self._match(
            remaining, low_dets, IOU_THRESHOLD
        )

        for t_idx, d_idx in matched2:
            det = low_dets[d_idx]
            remaining[t_idx].update(det["bbox"], det["confidence"])

        # ── Step 3: Create new tracks for unmatched high-conf dets ──
        for d_idx in unmatched_high:
            det = high_dets[d_idx]
            new_track = KalmanTrack(det["bbox"], det["class"], det["confidence"])
            self.tracks.append(new_track)

        # ── Step 4: Remove dead tracks ──────────────────────────────
        self.tracks = [
            t for t in self.tracks
            if t.time_since_update <= MAX_DISAPPEARED
        ]

        # Return only confirmed tracks (stable enough to display)
        return [t for t in self.tracks if t.is_confirmed()]

    # ── Internal: IoU Hungarian Matching ────────────────────────────

    def _match(
        self,
        tracks: list[KalmanTrack],
        detections: list[dict],
        threshold: float,
    ) -> tuple[list, list, list]:
        """
        Match tracks to detections using IoU + Hungarian algorithm.

        Returns:
            matched: [(track_idx, det_idx), ...]
            unmatched_tracks: [track_idx, ...]
            unmatched_dets: [det_idx, ...]
        """
        if not tracks or not detections:
            return [], list(range(len(tracks))), list(range(len(detections)))

        # Build IoU cost matrix
        iou_matrix = np.zeros((len(tracks), len(detections)), dtype=float)
        for i, track in enumerate(tracks):
            pred_bbox = track.get_predicted_bbox()
            for j, det in enumerate(detections):
                iou_matrix[i, j] = self._iou(pred_bbox, det["bbox"])

        # Hungarian algorithm (maximize IoU = minimize -IoU)
        row_ind, col_ind = linear_sum_assignment(-iou_matrix)

        matched = []
        unmatched_tracks = list(range(len(tracks)))
        unmatched_dets   = list(range(len(detections)))

        for r, c in zip(row_ind, col_ind):
            if iou_matrix[r, c] >= threshold:
                matched.append((r, c))
                unmatched_tracks.remove(r)
                unmatched_dets.remove(c)

        return matched, unmatched_tracks, unmatched_dets

    @staticmethod
    def _iou(box1: list, box2: list) -> float:
        """Intersection-over-Union between two [x1,y1,x2,y2] boxes."""
        x1 = max(box1[0], box2[0])
        y1 = max(box1[1], box2[1])
        x2 = min(box1[2], box2[2])
        y2 = min(box1[3], box2[3])

        intersection = max(0.0, x2 - x1) * max(0.0, y2 - y1)
        area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
        area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
        union = area1 + area2 - intersection

        return intersection / (union + 1e-6)
