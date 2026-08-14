"""
DRISHTI — Risk Intelligence Engine

Explainable, rule-based risk assessment system.
Every output is traceable to its inputs — no black-box AI decisions.

Formula:
    Risk Score = Object Severity × Trajectory Factor × Visibility Factor × Speed Factor
    (scaled 0–100, clamped)

Output:
    0–30  → SAFE        → "Continue driving"
    30–70 → CAUTION     → "Reduce speed"
    70–100→ HIGH_RISK   → "Brake / Immediate attention"

Each recommendation includes a natural language explanation.
"""

from utils.config import (
    SEVERITY_WEIGHTS, TRAJECTORY_FACTORS, VISIBILITY_MULTIPLIERS,
    SPEED_BRACKETS, RISK_SCALE_FACTOR,
    RISK_THRESHOLD_SAFE, RISK_THRESHOLD_CAUTION,
    INDIAN_INFRASTRUCTURE_CLASSES,
)



class RiskEngine:
    """
    Multi-factor risk scoring engine.
    Combines object class severity, trajectory interaction,
    visibility conditions, and driver speed into a single 0–100 score.
    """

    def calculate(
        self,
        tracks: list,
        trajectory_data: dict,
        visibility: str,
        speed_kmh: float,
    ) -> dict:
        """
        Compute overall risk for the current frame.

        Args:
            tracks:          confirmed KalmanTrack objects
            trajectory_data: output from TrajectoryEngine.predict()
            visibility:      "Clear" | "Moderate" | "Low"
            speed_kmh:       current vehicle speed (from UI slider)

        Returns:
            Full risk result dict (see below for schema).
        """
        vis_factor   = VISIBILITY_MULTIPLIERS.get(visibility, 1.0)
        speed_factor = self._speed_factor(speed_kmh)

        if not tracks:
            return self._empty_result(visibility, speed_kmh, vis_factor, speed_factor)

        # ── Evaluate every tracked object ─────────────────────────
        best_score   = 0.0
        best_entity  = None
        entity_risks = []

        for track in tracks:
            severity = SEVERITY_WEIGHTS.get(track.class_name, SEVERITY_WEIGHTS["default"])
            traj     = trajectory_data.get(track.id, {})
            traj_factor  = traj.get("trajectory_factor", TRAJECTORY_FACTORS["diverging"])
            interaction  = traj.get("interaction_type", "diverging")

            # Core risk formula
            raw   = severity * traj_factor * vis_factor * speed_factor
            score = min(100.0, raw * RISK_SCALE_FACTOR)

            # ── Indian Road Safety Override: Livestock & Stray Animals ──
            if track.class_name in {"cattle / bull", "cow", "horse", "dog", "sheep"} and interaction in {"direct", "near"}:
                score = max(75.0, score)

            # ── Indian Road Safety Override: Infrastructure & Obstacles ──
            if track.class_name in INDIAN_INFRASTRUCTURE_CLASSES and interaction in {"direct", "near"}:
                score = max(75.0, score)

            # ── Optical Tau Time-to-Collision (TTC) Override ──────────
            ttc_sec = traj.get("ttc_sec")
            if ttc_sec is not None and ttc_sec <= 2.5 and interaction in {"direct", "near"}:
                score = max(88.0, score)

            entity_risks.append({
                "track_id":    track.id,
                "class":       track.class_name,
                "confidence":  round(track.confidence, 2),
                "score":       round(score),
                "interaction": interaction,
                "ttc_sec":     ttc_sec,
            })

            if score > best_score:
                best_score  = score
                best_entity = {
                    "track_id":    track.id,
                    "class":       track.class_name,
                    "interaction": interaction,
                    "score":       round(score),
                    "traj_factor": traj_factor,
                    "vis_factor":  vis_factor,
                    "speed_factor":speed_factor,
                    "ttc_sec":     ttc_sec,
                }

        level, recommendation = self._classify(best_score)
        reasoning = self._build_reasoning(best_entity, visibility, speed_kmh)

        return {
            "score":          round(best_score),
            "level":          level,
            "recommendation": recommendation,
            "visibility":     visibility,
            "speed":          round(speed_kmh),
            "reasoning":      reasoning,
            "highest_entity": best_entity,
            "entity_risks":   entity_risks,
        }

    # ── Speed Factor ─────────────────────────────────────────────────

    def _speed_factor(self, speed_kmh: float) -> float:
        """Look up speed multiplier from configured brackets."""
        for threshold, factor in SPEED_BRACKETS:
            if speed_kmh <= threshold:
                return factor
        return SPEED_BRACKETS[-1][1]

    # ── Risk Classification ──────────────────────────────────────────

    def _classify(self, score: float) -> tuple[str, str]:
        """Map risk score to level label and driver recommendation."""
        if score >= RISK_THRESHOLD_CAUTION:
            return "HIGH_RISK", "BRAKE"
        elif score >= RISK_THRESHOLD_SAFE:
            return "CAUTION", "SLOW DOWN"
        else:
            return "SAFE", "SAFE"

    # ── Natural Language Reasoning ───────────────────────────────────

    def _build_reasoning(
        self,
        entity: dict | None,
        visibility: str,
        speed_kmh: float,
    ) -> str:
        """
        Construct a plain-English explanation of the risk assessment.
        This is what appears in the dashboard's reasoning panel.
        """
        parts = []

        if entity:
            class_label  = entity["class"].capitalize()
            interaction  = entity["interaction"]
            ttc_msg      = f" (IMPACT IN ~{entity['ttc_sec']}s!)" if entity.get("ttc_sec") is not None and entity["ttc_sec"] <= 3.0 else ""

            if interaction == "direct":
                if entity["class"] in {"cattle / bull", "cow", "horse", "dog", "sheep"}:
                    parts.append(f"CRITICAL HAZARD: Unpredictable {entity['class']} directly in vehicle path{ttc_msg}")
                elif entity["class"] in INDIAN_INFRASTRUCTURE_CLASSES:
                    parts.append(f"ROAD INFRASTRUCTURE ALERT: Unmarked {entity['class']} directly ahead in lane{ttc_msg}")
                else:
                    parts.append(f"{class_label} is directly in the vehicle path{ttc_msg}")
            elif interaction == "near":
                if entity["class"] in {"cattle / bull", "cow", "horse", "dog", "sheep"}:
                    parts.append(f"STRAY LIVESTOCK ALERT: {entity['class'].capitalize()} detected near roadway with crossing trajectory{ttc_msg}")
                elif entity["class"] in INDIAN_INFRASTRUCTURE_CLASSES:
                    parts.append(f"ROAD INFRASTRUCTURE ALERT: {class_label} detected near tire corridor")
                else:
                    parts.append(f"{class_label} trajectory may intersect the vehicle path{ttc_msg}")
            else:
                parts.append(f"{class_label} detected with diverging path")

        if visibility == "Low":
            parts.append("visibility is critically low")
        elif visibility == "Moderate":
            parts.append("visibility is reduced")

        if speed_kmh > 60:
            parts.append(f"vehicle is travelling at {round(speed_kmh)} km/h")
        elif speed_kmh > 30 and entity and entity["interaction"] != "diverging":
            parts.append(f"speed is {round(speed_kmh)} km/h")

        if not parts:
            return "No hazards detected. Road appears clear."

        sentence = ". ".join(parts)
        return sentence[0].upper() + sentence[1:] + "."

    # ── Empty Frame Result ───────────────────────────────────────────

    def _empty_result(
        self,
        visibility: str,
        speed_kmh: float,
        vis_factor: float,
        speed_factor: float,
    ) -> dict:
        """Return a safe baseline result when no objects are detected."""
        # Tiny base risk from visibility alone (not zero — uncertainty exists)
        base_score = round(max(0.0, (vis_factor - 1.0) * 20))

        return {
            "score":          base_score,
            "level":          "SAFE",
            "recommendation": "SAFE",
            "visibility":     visibility,
            "speed":          round(speed_kmh),
            "reasoning":      (
                "No hazards detected. Road appears clear."
                if visibility == "Clear"
                else f"No objects detected but visibility is {visibility.lower()}. Proceed carefully."
            ),
            "highest_entity": None,
            "entity_risks":   [],
        }
