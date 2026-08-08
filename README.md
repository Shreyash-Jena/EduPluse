# EduPulse: AI-Powered Attentiveness & Engagement Monitor

> **Current Version Tag**: `ver2` (Production-Grade Release)  
> **Previous Baseline Tag**: `ver1`

**EduPulse** is a real-time computer vision system built for monitoring student attentiveness, engagement, and proctoring events during online learning sessions and remote examinations. Powered by OpenCV and Google MediaPipe's Face Landmarker task API, EduPulse tracks facial blendshapes, 3D head orientation, lip movements, and user presence in real time, alerting users upon detecting drowsiness and compiling comprehensive post-session PDF telemetry reports.

---

## 🎥 Project Demonstration

Watch the working system demonstration on Google Drive:  
👉 **[EduPulse Video Demonstration](https://drive.google.com/file/d/16Tlnm1gtHLpGyv88-I6zU-gJ3dySWaw4/view?usp=drive_link)**

---

## 🌟 What's New in Version 2 (`ver2`)

`ver2` upgrades EduPulse from a basic proof-of-concept to a production-ready, asynchronous monitoring architecture:

- ⚡ **Asynchronous Producer-Consumer Thread Queue**: Decouples webcam frame ingestion from MediaPipe inference and UI rendering via a non-blocking `queue.Queue` (`FrameProducer`), maintaining smooth frame rates.
- 🛡️ **Rate-Limited Audio Alerts (`AlertManager`)**: Replaces unthrottled thread spawning with a thread-safe 3.0s cooldown buffer to prevent audio stutter and CPU thread leaks.
- 📊 **Sliding-Window Temporal Smoothing**: Implements rolling 15-frame history buffers (`collections.deque`) across drowsiness, speech, and head distraction channels to eliminate single-frame false triggers.
- 📈 **Dynamic Attention Scoring Engine**: Replaces static values with a real-time weighted attention scoring algorithm ($0.000 - 1.000$) accounting for drowsiness, distraction, speech, missing faces, and multi-user events.
- 📄 **Enhanced Telemetry & PDF Session Summary**: Upgrades PDF generation ([utils/report.py](file:///d:/major_projects/edu_pulse/EDU_PULSE_CODE/utils/report.py)) with percentage breakdowns and detailed time-series telemetry charts.

---

## 🚀 Core Features

- **Real-Time Facial Mesh Overlay**: Renders 468 3D facial landmarks, contours, and iris mesh connections live on screen.
- **Mood & Drowsiness Analysis**: Evaluates facial blendshape categories (e.g., eye closure, brow lowering, mouth opening) with temporal window smoothing.
- **Head Pose & Distraction Tracking**: Derives 3D Euler angles (Pitch, Yaw, Roll) from MediaPipe transformation matrices to detect head rotation (Looking Left, Right, Up, or Down).
- **Speech & Lip Movement Detection**: Monitors jaw and mouth opening dynamics over time to flag talking.
- **Presence & Multi-User Proctoring**: Flags instances where no face is present or multiple faces enter the frame, capturing evidence snapshots automatically.
- **Post-Session Telemetry & PDF Reports**: Aggregates event history over time and generates graph-rich PDF session summaries (`reports/session_report.pdf`).

---

## 📁 Repository Structure

```
EDU_PULSE_CODE/
├── main.py                # Asynchronous frame producer & application entry point
├── config.py              # Centralized directory paths, alert cooldowns & score weights
├── face_landmarker.task   # MediaPipe Face Landmarker model asset
├── requirements.txt       # Python dependencies
├── README.md              # Project documentation
├── .gitignore             # Git exclusion rules
├── utils/
│   ├── face_analysis.py   # Sliding-window blendshape & head direction analysis
│   ├── drawing.py         # Face mesh tesselation, contour & iris rendering
│   ├── audio_alert.py     # Thread-safe rate-limited AlertManager notification dispatch
│   ├── screenshot.py      # Automated event snapshot saver
│   └── report.py          # Dynamic telemetry graphing & ReportLab PDF builder
├── screenshots/           # Saved evidence snapshots (.jpg)
└── reports/               # Generated session PDF summaries (.pdf)
```

---

## 💡 How It Works

1. **Asynchronous Frame Ingestion & Landmark Tracking**:
   - `main.py` starts a background `FrameProducer` thread reading OpenCV webcam frames into a bounded queue.
   - The main consumer thread pops frames, converts them to RGB format, and processes them via MediaPipe's `FaceLandmarker`.

2. **Facial Feature Analysis & Temporal Smoothing** (`utils/face_analysis.py`):
   - **Drowsiness**: Scores `eyeClosedLeft`, `eyeClosedRight`, `browDownLeft`, `browDownRight`, `mouthOpen`, and `cheekPuff`. Frame indicators are pushed to a rolling 15-frame buffer (`drowsy_buffer`) to filter out natural blinks.
   - **Speech**: Evaluates `jawOpen1`, `mouthClose1`, `mouthFunnel1`, `mouthPucker`. Continuous lip movement exceeding 0.5s triggers `talking_buffer` tracking.
   - **Head Direction**: Extracts rotation matrix subcomponents, converts them to Euler angles (yaw, pitch, roll), and updates `distraction_buffer`.

3. **Dynamic Attention Calculation**:
   - Every frame receives a real-time attention score:
     $$\text{Score} = \max\left(0, 1.0 - w_{\text{drowsy}} - w_{\text{distraction}} - w_{\text{talking}} - w_{\text{no\_face}}\right)$$
   - Weights $w$ are configurable in [config.py](file:///d:/major_projects/edu_pulse/EDU_PULSE_CODE/config.py).

4. **PDF Report Generation** (`utils/report.py`):
   - Pressing `'q'` terminates the monitor, stops background threads, and executes `generate_report_pdf()` to compile time-series charts and telemetry summaries into `reports/session_report.pdf`.

---

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- System Webcam

### Step-by-Step Installation

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/Shreyash-Jena/EduPulse.git
   cd EduPulse
   ```

2. **Install Required Packages**:
   ```bash
   pip install -r requirements.txt reportlab matplotlib numpy
   ```

3. **Run EduPulse**:
   ```bash
   python main.py
   ```
   *Press `q` at any time to exit the monitor and generate the PDF session report.*

---

## 🔄 Version Comparison

| Feature | `ver1` (Baseline) | `ver2` (Production Release) |
| :--- | :--- | :--- |
| **Frame Acquisition** | Synchronous (Main UI Thread) | Asynchronous Thread Queue (`FrameProducer`) |
| **Audio Alerting** | Unthrottled thread spawning (Thread Leak) | Rate-limited `AlertManager` with 3.0s cooldown |
| **Noise Filtering** | Single-frame instant triggers | 15-frame sliding window temporal smoothing |
| **Attention Scoring** | Hardcoded string output | Real-time dynamic weighted score calculation |
| **Telemetry Summary** | Single graph series | Dynamic score + metric percentage breakdown |

---

## 📜 License & Acknowledgments
Built with Python, OpenCV, MediaPipe, ReportLab, and Matplotlib.
