import time
from dataclasses import dataclass, field
from collections import defaultdict


@dataclass
class ExerciseLog:
    reps: int = 0
    good_reps: int = 0
    warn_reps: int = 0


@dataclass
class SessionStats:
    start_time: float = field(default_factory=time.time)
    logs: dict = field(default_factory=lambda: defaultdict(ExerciseLog))
    rep_timestamps: list = field(default_factory=list)

    def record_rep(self, exercise_name: str, severity: str):
        log = self.logs[exercise_name]
        log.reps += 1
        if severity == "good":
            log.good_reps += 1
        else:
            log.warn_reps += 1
        self.rep_timestamps.append(time.time())

    @property
    def elapsed(self) -> str:
        secs = int(time.time() - self.start_time)
        m, s = divmod(secs, 60)
        return f"{m:02d}:{s:02d}"

    @property
    def total_reps(self) -> int:
        return sum(l.reps for l in self.logs.values())

    def form_score(self, exercise_name: str) -> int:
        log = self.logs.get(exercise_name)
        if not log or log.reps == 0:
            return 100
        return int((log.good_reps / log.reps) * 100)

    def summary(self) -> list:
        return [
            {"exercise": name, "reps": log.reps, "form_score": self.form_score(name)}
            for name, log in self.logs.items()
        ]
