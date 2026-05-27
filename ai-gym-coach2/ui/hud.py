import cv2
import numpy as np

DARK     = (18, 18, 22)
PANEL_BG = (28, 28, 34)
WHITE    = (240, 240, 245)
MUTED    = (130, 130, 140)
GREEN    = (80, 220, 100)
YELLOW   = (50, 200, 240)
RED      = (80, 80, 230)
ACCENT   = (200, 160, 80)


def _overlay_rect(frame, x1, y1, x2, y2, color, alpha: float):
    sub = frame[y1:y2, x1:x2]
    rect = np.full_like(sub, color)
    cv2.addWeighted(rect, alpha, sub, 1 - alpha, 0, sub)
    frame[y1:y2, x1:x2] = sub


def draw_hud(frame, exercise, result, session, fps: float, prev_counter: int):
    h, w = frame.shape[:2]
    ex_color = exercise.color
    severity = result.feedback_severity

    fb_color = {"good": GREEN, "warn": YELLOW, "error": RED}.get(severity, MUTED)

    # Left panel
    panel_w = 260
    _overlay_rect(frame, 0, 0, panel_w, h, PANEL_BG, 0.72)

    cv2.putText(frame, exercise.name.upper(), (16, 38),
                cv2.FONT_HERSHEY_DUPLEX, 0.72, ex_color, 1, cv2.LINE_AA)
    cv2.line(frame, (16, 48), (panel_w - 16, 48), MUTED, 1)

    rep_str = str(result.counter)
    (tw, _), _ = cv2.getTextSize(rep_str, cv2.FONT_HERSHEY_DUPLEX, 4.2, 3)
    cv2.putText(frame, rep_str, ((panel_w - tw) // 2, 148),
                cv2.FONT_HERSHEY_DUPLEX, 4.2, ex_color, 3, cv2.LINE_AA)
    cv2.putText(frame, "REPS", (panel_w // 2 - 22, 172),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, MUTED, 1, cv2.LINE_AA)

    badge_color = GREEN if result.stage == "up" else ACCENT
    cv2.putText(frame, f"STAGE  {result.stage.upper()}", (16, 210),
                cv2.FONT_HERSHEY_SIMPLEX, 0.52, badge_color, 1, cv2.LINE_AA)

    if result.angle is not None:
        cv2.putText(frame, f"ANGLE  {int(result.angle)}\u00b0", (16, 240),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.52, MUTED, 1, cv2.LINE_AA)

    form_pct = session.form_score(exercise.name)
    cv2.putText(frame, f"FORM  {form_pct}%", (16, 260),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, MUTED, 1, cv2.LINE_AA)
    bar_x, bar_y, bar_w, bar_h = 16, 268, panel_w - 32, 6
    cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), DARK, -1)
    fill_w = int(bar_w * form_pct / 100)
    bar_fill = GREEN if form_pct >= 75 else (YELLOW if form_pct >= 50 else RED)
    if fill_w > 0:
        cv2.rectangle(frame, (bar_x, bar_y), (bar_x + fill_w, bar_y + bar_h), bar_fill, -1)

    # Feedback banner
    fb_y = h - 80
    _overlay_rect(frame, 0, fb_y, panel_w, h, PANEL_BG, 0.85)
    cv2.line(frame, (16, fb_y + 4), (panel_w - 16, fb_y + 4), fb_color, 2)
    words = result.feedback.split()
    lines, line = [], ""
    for word in words:
        test = f"{line} {word}".strip()
        (tw2, _), _ = cv2.getTextSize(test, cv2.FONT_HERSHEY_SIMPLEX, 0.58, 1)
        if tw2 > panel_w - 32:
            lines.append(line); line = word
        else:
            line = test
    lines.append(line)
    for i, ln in enumerate(lines[:2]):
        cv2.putText(frame, ln, (16, fb_y + 28 + i * 24),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.58, fb_color, 1, cv2.LINE_AA)

    # Top-right stats
    stats_x = w - 190
    _overlay_rect(frame, stats_x, 0, w, 95, PANEL_BG, 0.65)
    cv2.putText(frame, session.elapsed, (stats_x + 12, 32),
                cv2.FONT_HERSHEY_DUPLEX, 0.8, WHITE, 1, cv2.LINE_AA)
    cv2.putText(frame, "SESSION", (stats_x + 12, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 0.38, MUTED, 1, cv2.LINE_AA)
    cv2.putText(frame, str(session.total_reps), (stats_x + 12, 82),
                cv2.FONT_HERSHEY_DUPLEX, 0.8, ACCENT, 1, cv2.LINE_AA)
    cv2.putText(frame, "TOTAL REPS", (stats_x + 55, 82),
                cv2.FONT_HERSHEY_SIMPLEX, 0.38, MUTED, 1, cv2.LINE_AA)

    # Bottom bar
    _overlay_rect(frame, 0, h - 30, w, h, DARK, 0.80)
    cv2.putText(frame, f"FPS {int(fps):2d}", (w - 72, h - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.4, MUTED, 1, cv2.LINE_AA)
    hints = "[1] Squat  [2] Curl  [3] Push-Up  [4] Lunge  [R] Reset  [S] Summary  [Q] Quit"
    cv2.putText(frame, hints, (panel_w + 12, h - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.38, MUTED, 1, cv2.LINE_AA)

    # Rep flash
    if result.counter > prev_counter:
        _overlay_rect(frame, panel_w, 0, w, h, ex_color, 0.12)


def draw_summary(frame, session, exercises: dict):
    h, w = frame.shape[:2]
    _overlay_rect(frame, 0, 0, w, h, DARK, 0.88)
    cv2.putText(frame, "SESSION SUMMARY", (w // 2 - 170, 70),
                cv2.FONT_HERSHEY_DUPLEX, 1.3, WHITE, 2, cv2.LINE_AA)
    cv2.putText(frame, f"Duration: {session.elapsed}   Total reps: {session.total_reps}",
                (w // 2 - 200, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.6, MUTED, 1, cv2.LINE_AA)
    cv2.line(frame, (60, 125), (w - 60, 125), MUTED, 1)

    for i, row in enumerate(session.summary()):
        y = 175 + i * 70
        ex = exercises.get(row["exercise"])
        color = ex.color if ex else WHITE
        score = row["form_score"]
        score_color = GREEN if score >= 75 else (YELLOW if score >= 50 else RED)
        cv2.putText(frame, row["exercise"].upper(), (80, y),
                    cv2.FONT_HERSHEY_DUPLEX, 0.85, color, 1, cv2.LINE_AA)
        cv2.putText(frame, f"{row['reps']} reps", (80, y + 26),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, MUTED, 1, cv2.LINE_AA)
        bar_w = 300
        cv2.rectangle(frame, (w // 2, y - 10), (w // 2 + bar_w, y + 4), PANEL_BG, -1)
        fill = int(bar_w * score / 100)
        if fill > 0:
            cv2.rectangle(frame, (w // 2, y - 10), (w // 2 + fill, y + 4), score_color, -1)
        cv2.putText(frame, f"Form {score}%", (w // 2 + bar_w + 12, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, score_color, 1, cv2.LINE_AA)

    cv2.putText(frame, "Press any key to continue", (w // 2 - 140, h - 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, MUTED, 1, cv2.LINE_AA)
