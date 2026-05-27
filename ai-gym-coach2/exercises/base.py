from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from collections import deque
import time
import numpy as np


@dataclass
class RepResult:
    angle: float | None
    stage: str
    counter: int
    feedback: str
    feedback_severity: str  # "good" | "warn" | "error"
    joint_angles: dict = field(default_factory=dict)


class BaseExercise(ABC):
    SMOOTHING_WINDOW = 5
    REP_COOLDOWN = 0.4

    def __init__(self):
        self.counter: int = 0
        self.stage: str = "up"
        self._angle_history: deque = deque(maxlen=self.SMOOTHING_WINDOW)
        self._last_rep_time: float = 0.0
        self.feedback_history: list = []

    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def key(self) -> str: ...

    @property
    @abstractmethod
    def color(self) -> tuple: ...

    @property
    @abstractmethod
    def thresholds(self) -> dict: ...

    @abstractmethod
    def extract_angles(self, landmarks) -> tuple: ...

    @abstractmethod
    def check_form(self, angle: float, extra: dict) -> tuple: ...

    def process(self, landmarks) -> RepResult:
        raw_angle, error, extra = self.extract_angles(landmarks)
        if error:
            return RepResult(None, self.stage, self.counter, error, "error")
        self._angle_history.append(raw_angle)
        angle = float(np.mean(self._angle_history))
        self._update_stage(angle)
        feedback, severity = self.check_form(angle, extra)
        return RepResult(angle=angle, stage=self.stage, counter=self.counter,
                         feedback=feedback, feedback_severity=severity, joint_angles=extra)

    def _update_stage(self, angle: float):
        t = self.thresholds
        now = time.time()
        if angle > t["stage_up"]:
            self.stage = "up"
        if (angle < t["stage_down"] and self.stage == "up"
                and now - self._last_rep_time > self.REP_COOLDOWN):
            self.stage = "down"
            self.counter += 1
            self._last_rep_time = now

    def reset(self):
        self.counter = 0
        self.stage = "up"
        self._angle_history.clear()
        self._last_rep_time = 0.0
        self.feedback_history.clear()

    @staticmethod
    def calculate_angle(a, b, c) -> float:
        a, b, c = np.array(a), np.array(b), np.array(c)
        ba, bc = a - b, c - b
        cosine = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc) + 1e-8)
        return float(np.degrees(np.arccos(np.clip(cosine, -1.0, 1.0))))

    @staticmethod
    def best_side(landmarks, joint_names: list, mp_pose) -> str:
        lm = mp_pose.PoseLandmark
        left  = sum(landmarks[getattr(lm, f"LEFT_{j}").value].visibility  for j in joint_names)
        right = sum(landmarks[getattr(lm, f"RIGHT_{j}").value].visibility for j in joint_names)
        return "LEFT" if left >= right else "RIGHT"

    @staticmethod
    def get_point(landmarks, landmark_enum) -> tuple:
        p = landmarks[landmark_enum.value]
        return [p.x, p.y], p.visibility
