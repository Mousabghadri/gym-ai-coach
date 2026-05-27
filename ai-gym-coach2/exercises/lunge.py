import mediapipe as mp
from .base import BaseExercise

_lm = mp.solutions.pose.PoseLandmark


class Lunge(BaseExercise):

    @property
    def name(self) -> str:
        return "Lunge"

    @property
    def key(self) -> str:
        return "4"

    @property
    def color(self) -> tuple:
        return (200, 80, 255)

    @property
    def thresholds(self) -> dict:
        return {"stage_up": 160, "stage_down": 95,
                "warn_deeper": 115, "warn_stand": 145}

    def extract_angles(self, landmarks):
        lm = mp.solutions.pose.PoseLandmark

        def knee_angle(prefix):
            hip_pt,  hv  = self.get_point(landmarks, getattr(lm, f"{prefix}_HIP"))
            knee_pt, kv  = self.get_point(landmarks, getattr(lm, f"{prefix}_KNEE"))
            ankle_pt, av = self.get_point(landmarks, getattr(lm, f"{prefix}_ANKLE"))
            if min(hv, kv, av) < 0.55:
                return None
            return self.calculate_angle(hip_pt, knee_pt, ankle_pt)

        l_angle = knee_angle("LEFT")
        r_angle = knee_angle("RIGHT")

        if l_angle is None and r_angle is None:
            return None, "Step back — show full body", {}

        if l_angle is None:
            primary = r_angle
        elif r_angle is None:
            primary = l_angle
        else:
            primary = l_angle if l_angle < r_angle else r_angle

        l_hip = landmarks[lm.LEFT_HIP.value]
        r_hip = landmarks[lm.RIGHT_HIP.value]
        hip_drop = abs(l_hip.y - r_hip.y) if min(l_hip.visibility, r_hip.visibility) > 0.5 else None
        return primary, None, {"hip_drop": hip_drop}

    def check_form(self, angle: float, extra: dict) -> tuple:
        t = self.thresholds
        hip_drop = extra.get("hip_drop")
        if hip_drop is not None and hip_drop > 0.06:
            return "Keep hips level", "error"
        if self.stage == "down" and angle > t["warn_deeper"]:
            return "Lunge deeper", "warn"
        if self.stage == "up" and angle < t["warn_stand"]:
            return "Stand up fully", "warn"
        return "Good form", "good"
