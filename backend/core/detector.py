"""
DRISHTI — Object Detection Module
Wraps YOLOv8n from ultralytics for real-time object detection.

AI performs PERCEPTION only. Decision logic lives in risk_engine.py.
"""

import numpy as np
from utils.config import (
    YOLO_MODEL, DETECTION_CONF, DETECTION_IMGSZ, RELEVANT_CLASSES
)


class DrishtiDetector:
    """
    Lightweight wrapper around YOLOv8n for DRISHTI detection.
    Filters to road-relevant classes and outputs normalized detection dicts.
    """

    def __init__(self):
        self.model = None
        self._load_model()

    def _load_model(self):
        """
        Load YOLO model. On first run, ultralytics auto-downloads weights.
        Uses CPU by default (compatible with Intel Iris Xe and all setups).
        """
        try:
            from ultralytics import YOLO
            print(f"[Detector] Loading model: {YOLO_MODEL}")
            self.model = YOLO(YOLO_MODEL)
            print("[Detector] Model loaded successfully.")
        except ImportError:
            raise RuntimeError(
                "ultralytics not installed. Run: pip install ultralytics"
            )
        except Exception as e:
            raise RuntimeError(f"[Detector] Failed to load model: {e}")

    def detect(self, frame: np.ndarray) -> list[dict]:
        """
        Run detection on a single BGR frame.

        Args:
            frame: OpenCV BGR image (numpy array)

        Returns:
            List of detection dicts:
            [
                {
                    "bbox": [x1, y1, x2, y2],   # pixel coords
                    "class": "person",
                    "class_id": 0,
                    "confidence": 0.87
                },
                ...
            ]
        """
        if self.model is None:
            return []

        results = self.model.predict(
            source=frame,
            conf=DETECTION_CONF,
            imgsz=DETECTION_IMGSZ,
            device="cpu",      # Force CPU — Intel Iris Xe stable path
            verbose=False,     # Suppress per-frame console spam
            stream=False,
        )

        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue

            for box in boxes:
                class_id = int(box.cls[0])

                # Skip classes we don't care about (e.g., traffic lights, umbrellas)
                if class_id not in RELEVANT_CLASSES:
                    continue

                confidence = float(box.conf[0])
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                class_name = result.names.get(class_id, "unknown")
                if class_name == "cow":
                    class_name = "cattle / bull"

                detections.append({
                    "bbox":       [x1, y1, x2, y2],
                    "class":      class_name,
                    "class_id":   class_id,
                    "confidence": confidence,
                })

        # ── Rider vs Pedestrian Filter ─────────────────────────────
        # If a person is detected overlapping with a motorcycle, bicycle, or car ahead,
        # classify as 'rider' rather than 'person' to prevent false alarms on motorists.
        veh_boxes = [d["bbox"] for d in detections if d["class"] in {"motorcycle", "bicycle", "car", "truck", "bus"}]
        for d in detections:
            if d["class"] == "person" and veh_boxes:
                px1, py1, px2, py2 = d["bbox"]
                pcx, pcy = (px1 + px2) / 2.0, (py1 + py2) / 2.0
                for (vx1, vy1, vx2, vy2) in veh_boxes:
                    if vx1 <= pcx <= vx2 and vy1 <= pcy <= vy2:
                        d["class"] = "rider"
                        break

        return detections

