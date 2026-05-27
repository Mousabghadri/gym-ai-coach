"""
AI Gym Coach — Real-time exercise form analysis using computer vision.

Controls:
    1   Squat
    2   Bicep Curl
    3   Push-Up
    4   Lunge
    R   Reset current exercise counter
    S   Toggle session summary screen
    Q   Quit
"""

import time
import cv2
import mediapipe as mp

from exercises import Squat, BicepCurl, PushUp, Lunge
from exercises.base import RepResult
from ui import draw_hud, draw_summary
from utils import SessionStats
from audio import play_rep, play_start


# ── Configuration ─────────────────────────────────────────────────────────────

CAMERA_INDEX    = 0
FLIP_HORIZONTAL = True

POSE_CONFIG = dict(
    min_detection_confidence=0.55,
    min_tracking_confidence=0.55,
    model_complexity=1,
)

LANDMARK_STYLE    = mp.solutions.drawing_utils.DrawingSpec(
    color=(0, 210, 255), thickness=2, circle_radius=3)
CONNECTION_STYLE  = mp.solutions.drawing_utils.DrawingSpec(
    color=(200, 200, 200), thickness=2)


# ── Main ──────────────────────────────────────────────────────────────────────

def build_registry() -> dict:
    exercises = [Squat(), BicepCurl(), PushUp(), Lunge()]
    return {ex.key: ex for ex in exercises}


def run():
    registry          = build_registry()
    exercises_by_name = {ex.name: ex for ex in registry.values()}
    current           = registry["1"]
    session           = SessionStats()
    prev_count        = 0
    show_summary      = False

    mp_pose    = mp.solutions.pose
    mp_drawing = mp.solutions.drawing_utils

    fps_history = [30.0] * 10
    last_frame  = time.time()

    play_start()

    with mp_pose.Pose(**POSE_CONFIG) as pose:
        cap = cv2.VideoCapture(CAMERA_INDEX)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        if not cap.isOpened():
            raise RuntimeError(f"Cannot open camera index {CAMERA_INDEX}. "
                               "Try changing CAMERA_INDEX to 1 or 2.")

        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("[WARN] Frame capture failed — retrying...")
                    continue

                if FLIP_HORIZONTAL:
                    frame = cv2.flip(frame, 1)

                # FPS
                now = time.time()
                fps_history.append(1.0 / max(now - last_frame, 1e-6))
                fps_history.pop(0)
                fps = sum(fps_history) / len(fps_history)
                last_frame = now

                # Pose estimation
                rgb     = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = pose.process(rgb)

                if results.pose_landmarks:
                    mp_drawing.draw_landmarks(
                        frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                        LANDMARK_STYLE, CONNECTION_STYLE)

                    result = current.process(results.pose_landmarks.landmark)

                    if result.counter > prev_count:
                        session.record_rep(current.name, result.feedback_severity)
                        play_rep()
                        prev_count = result.counter
                else:
                    result = RepResult(
                        angle=None, stage=current.stage, counter=current.counter,
                        feedback="No body detected — step into frame",
                        feedback_severity="error")

                # Render
                if show_summary:
                    draw_summary(frame, session, exercises_by_name)
                else:
                    draw_hud(frame, current, result, session, fps, prev_count)

                cv2.imshow("AI Gym Coach", frame)

                # Key handling
                key = cv2.waitKey(1) & 0xFF

                if key == ord("q"):
                    break
                elif key == ord("r"):
                    current.reset()
                    prev_count = 0
                elif key == ord("s"):
                    show_summary = not show_summary
                elif show_summary:
                    show_summary = False
                elif chr(key) in registry and chr(key) != current.key:
                    current    = registry[chr(key)]
                    prev_count = current.counter
                    play_start()

        finally:
            cap.release()
            cv2.destroyAllWindows()

    # Terminal summary
    print("\n── Session Summary ──────────────────")
    print(f"  Duration  : {session.elapsed}")
    print(f"  Total reps: {session.total_reps}")
    for row in session.summary():
        print(f"  {row['exercise']:12s}  {row['reps']:3d} reps   Form {row['form_score']}%")
    print("─────────────────────────────────────\n")


if __name__ == "__main__":
    run()
