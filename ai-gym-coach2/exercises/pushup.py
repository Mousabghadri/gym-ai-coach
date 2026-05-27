import mediapipe as mp
from .base import BaseExercise

_lm = mp.solutions.pose.PoseLandmark


class PushUp(BaseExercise):

    @property
    def name(self) -> str:
        return "Push-Up"

    @property
    def key(self) -> str:
        return "3"

    @property
    def color(self) -> tuple:
        return (255, 160, 30)

    @property
    def thresholds(self) -> dict:
        return {"stage_up": 155, "stage_down": 70,
                "warn_push_up": 120, "warn_go_lower": 90}

    def extract_angles(self, landmarks):
        side = self.best_side(landmarks, ["SHOULDER", "ELBOW", "WRIST"], mp.solutions.pose)
        shoulder_lm = getattr(_lm, f"{side}_SHOULDER")
        elbow_lm    = getattr(_lm, f"{side}_ELBOW")
        wrist_lm    = getattr(_lm, f"{side}_WRIST")
        hip_lm      = getattr(_lm, f"{side}_HIP")
        ankle_lm    = getattr(_lm, f"{side}_ANKLE")

        shoulder_pt, sv = self.get_point(landmarks, shoulder_lm)
        elbow_pt,    ev = self.get_point(landmarks, elbow_lm)
        wrist_pt,    wv = self.get_point(landmarks, wrist_lm)

        if min(sv, ev, wv) < 0.55:
            return None, "Show full upper body from side", {}

        angle = self.calculate_angle(shoulder_pt, elbow_pt, wrist_pt)
        hip_pt,   hv = self.get_point(landmarks, hip_lm)
        ankle_pt, av = self.get_point(landmarks, ankle_lm)
        plank_angle = self.calculate_angle(shoulder_pt, hip_pt, ankle_pt) if min(hv, av) > 0.5 else None
        return angle, None, {"plank_angle": plank_angle}

    def check_form(self, angle: float, extra: dict) -> tuple:
        t = self.thresholds
        plank = extra.get("plank_angle")
        if plank is not None and plank < 155:
            return "Keep hips level — maintain plank", "error"
        if self.stage == "up" and angle < t["warn_push_up"]:
            return "Push up fully", "warn"
        if self.stage == "down" and angle > t["warn_go_lower"]:
            return "Go lower", "warn"
        return "Good form", "good"
