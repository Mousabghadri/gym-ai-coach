import mediapipe as mp
from .base import BaseExercise

_lm = mp.solutions.pose.PoseLandmark


class BicepCurl(BaseExercise):

    @property
    def name(self) -> str:
        return "Bicep Curl"

    @property
    def key(self) -> str:
        return "2"

    @property
    def color(self) -> tuple:
        return (0, 200, 255)

    @property
    def thresholds(self) -> dict:
        return {"stage_up": 150, "stage_down": 50,
                "warn_curl_higher": 80, "warn_lower_full": 100}

    def extract_angles(self, landmarks):
        side = self.best_side(landmarks, ["SHOULDER", "ELBOW", "WRIST"], mp.solutions.pose)
        shoulder_lm = getattr(_lm, f"{side}_SHOULDER")
        elbow_lm    = getattr(_lm, f"{side}_ELBOW")
        wrist_lm    = getattr(_lm, f"{side}_WRIST")
        hip_lm      = getattr(_lm, f"{side}_HIP")

        shoulder_pt, sv = self.get_point(landmarks, shoulder_lm)
        elbow_pt,    ev = self.get_point(landmarks, elbow_lm)
        wrist_pt,    wv = self.get_point(landmarks, wrist_lm)

        if min(sv, ev, wv) < 0.55:
            return None, "Show upper body & arms", {}

        angle = self.calculate_angle(shoulder_pt, elbow_pt, wrist_pt)
        hip_pt, hv = self.get_point(landmarks, hip_lm)
        elbow_drift = self.calculate_angle(shoulder_pt, hip_pt, elbow_pt) if hv > 0.5 else None
        return angle, None, {"elbow_drift": elbow_drift}

    def check_form(self, angle: float, extra: dict) -> tuple:
        t = self.thresholds
        drift = extra.get("elbow_drift")
        if drift is not None and drift > 30:
            return "Keep elbow close to body", "error"
        if self.stage == "up" and angle > t["warn_curl_higher"]:
            return "Curl higher", "warn"
        if self.stage == "down" and angle < t["warn_lower_full"]:
            return "Lower the weight fully", "warn"
        return "Good form", "good"
