# 🏋️ AI Gym Coach

A real-time exercise form analyzer and rep counter powered by computer vision. No gym membership required — just your webcam.

---

## ✨ Features

- **Real-time pose estimation** using Google's MediaPipe — runs fully locally, no API needed
- **4 exercises supported:** Squat, Bicep Curl, Push-Up, Lunge
- **Automatic rep counting** with audio feedback on every completed rep
- **Form scoring** — tracks feedback severity per rep and gives you a form quality percentage
- **Session summary** showing total reps, time elapsed, and form score per exercise
- **Smooth FPS display** using a rolling average for stable performance readout
- **Keyboard controls** for switching exercises, resetting counters, and viewing your summary

---

## 📸 Demo

> *Coming soon — add a GIF or screenshot of the app running here*

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- A webcam

### Installation

```bash
# Clone the repository
git clone https://github.com/Mousabghadri/Gym-Ai-Coach.git
cd Gym-Ai-Coach/ai-gym-coach2

# Install dependencies
pip install -r requirements.txt
```

### Run

```bash
python main.py
```

> **Tip:** If your webcam isn't detected, open `main.py` and change `CAMERA_INDEX = 0` to `1` or `2`.

---

## 🎮 Controls

| Key | Action |
|-----|--------|
| `1` | Squat |
| `2` | Bicep Curl |
| `3` | Push-Up |
| `4` | Lunge |
| `R` | Reset current exercise counter |
| `S` | Toggle session summary screen |
| `Q` | Quit |

---

## 🗂️ Project Structure

```
ai-gym-coach2/
├── main.py            # Entry point — camera loop & key handling
├── requirements.txt
├── exercises/         # One class per exercise (Squat, BicepCurl, etc.)
├── ui/                # HUD and summary screen rendering
├── audio/             # Rep and start sound playback
└── utils/             # SessionStats and shared helpers
```

---

## 🛠️ Tech Stack

| Library | Purpose |
|---------|---------|
| [MediaPipe](https://mediapipe.dev/) | Body landmark detection |
| [OpenCV](https://opencv.org/) | Camera capture & frame rendering |
| [NumPy](https://numpy.org/) | Angle calculations |
| [sounddevice](https://python-sounddevice.readthedocs.io/) | Audio feedback |

---

## ➕ Adding a New Exercise

1. Create a new class in `exercises/` that inherits from `ExerciseBase`
2. Implement `process(landmarks)` — return a `RepResult`
3. Register it in `main.py`'s `build_registry()` with a key

---

## 🙌 Author

Made by [Mousab Ghadri](https://github.com/Mousabghadri)

---

## 📄 License

This project is open source under the [MIT License](LICENSE).
