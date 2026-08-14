"""
DRISHTI — Visibility Estimation Module

Estimates environmental visibility from a video frame using classic
computer vision metrics. No neural network required.

Three metrics are measured:
1. Sharpness    — Laplacian variance (blurry frames = low sharpness)
2. Brightness   — Mean pixel intensity (dark night or washed-out fog)
3. Contrast     — Standard deviation of pixel values

These are combined into: "Clear" | "Moderate" | "Low"

Purpose: Adjust the Risk Engine multiplier, not to "see through" fog.
"""

import cv2
import numpy as np
from utils.config import (
    SHARPNESS_LOW, SHARPNESS_MODERATE,
    BRIGHTNESS_DARK, BRIGHTNESS_BRIGHT,
)


class VisibilityEstimator:
    """
    Lightweight visibility estimator.
    Call estimate() on every Nth frame (no need for every frame).
    """

    def __init__(self):
        # Cached result — updated every ~10 processed frames
        self._cache = "Clear"
        self._frame_count = 0
        self._update_interval = 10   # recalculate every 10 frames

    def estimate(self, frame: np.ndarray) -> str:
        """
        Estimate visibility from a BGR frame.

        Args:
            frame: OpenCV BGR image

        Returns:
            "Clear" | "Moderate" | "Low"
        """
        self._frame_count += 1

        # Only recompute every N frames for performance
        if self._frame_count % self._update_interval != 0:
            return self._cache

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # ── Sharpness: Laplacian variance ──────────────────────────
        # High variance = sharp edges (clear image)
        # Low variance = blurry/foggy/out-of-focus
        sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())

        # ── Brightness: Mean pixel intensity ───────────────────────
        # Very dark = nighttime, very bright = overexposed/foggy
        brightness = float(np.mean(gray))

        # ── Classify ───────────────────────────────────────────────
        # LOW visibility: very blurry OR very dark OR washed out
        if (
            sharpness < SHARPNESS_LOW
            or brightness < BRIGHTNESS_DARK
            or brightness > BRIGHTNESS_BRIGHT
        ):
            result = "Low"

        # MODERATE: slightly blurry or borderline bright
        elif (
            sharpness < SHARPNESS_MODERATE
            or brightness < 70
            or brightness > 195
        ):
            result = "Moderate"

        # CLEAR: sharp, well-lit, good contrast
        else:
            result = "Clear"

        self._cache = result
        return result

    def get_debug_info(self, frame: np.ndarray) -> dict:
        """
        Return raw metrics for debugging and logging.
        Not used in the main pipeline — useful during development.
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return {
            "sharpness":  round(float(cv2.Laplacian(gray, cv2.CV_64F).var()), 2),
            "brightness": round(float(np.mean(gray)), 2),
            "contrast":   round(float(np.std(gray)), 2),
            "visibility": self._cache,
        }
