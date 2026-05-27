import mediapipe as mp
from .base import BaseExercise

_lm = mp.solutions.pose.PoseLandmark


class Squat(BaseExercise):

    @property
    def name(self) -> str:
        return "Squat"

    @property
    def key(self) -> str:
        return "1"

    @property
    def color(self) -> tuple:
        return (80, 220, 100)

    @property
    def thresholds(self) -> dict:
        return {"stage_up": 165, "stage_down": 90,
                "warn_not_deep": 110, "warn_not_straight": 140}

    def extract_angles(self, landmarks):
        side = self.best_side(landmarks, ["HIP", "KNEE", "ANKLE"], mp.solutions.pose)
        hip_lm      = getattr(_lm, f"{side}_HIP")
        knee_lm     = getattr(_lm, f"{side}_KNEE")
        ankle_lm    = getattr(_lm, f"{side}_ANKLE")
        shoulder_lm = getattr(_lm, f"{side}_SHOULDER")

        hip_pt,  hv  = self.get_point(landmarks, hip_lm)
        knee_pt, kv  = self.get_point(landmarks, knee_lm)
        ankle_pt, av = self.get_point(landmarks, ankle_lm)

        if min(hv, kv, av) < 0.55:
            return None, "Step back — show full body", {}

        knee_angle = self.calculate_angle(hip_pt, knee_pt, ankle_pt)
        shoulder_pt, sv = self.get_point(landmarks, shoulder_lm)
        back_angle = self.calculate_angle(shoulder_pt, hip_pt, knee_pt) if sv > 0.5 else None
        return knee_angle, None, {"back_angle": back_angle}

    def check_form(self, angle: float, extra: dict) -> tuple:
        t = self.thresholds
        back = extra.get("back_angle")
        if back is not None and back < 140:
            return "Keep your back straight", "error"
        if self.stage == "down" and angle > t["warn_not_deep"]:
            return "Go deeper", "warn"
        if self.stage == "up" and angle < t["warn_not_straight"]:
            return "Stand up fully", "warn"
        return "Good form", "good"
