# EduPulse: AI-Powered Attentiveness & Engagement Monitor

> **Version Tag**: `ver1` (Baseline Release)

**EduPulse** is a real-time computer vision system built for monitoring student attentiveness, engagement, and proctoring events during online learning sessions and remote examinations. Powered by OpenCV and Google MediaPipe's Face Landmarker task API, EduPulse tracks facial blendshapes, head orientation, lip movements, and user presence in real time, alerting users upon detecting drowsiness and compiling comprehensive post-session PDF telemetry reports.

---

## 🎥 Project Demonstration

Watch the working system demonstration on Google Drive:
👉 **[EduPulse Video Demonstration](https://drive.google.com/file/d/16Tlnm1gtHLpGyv88-I6zU-gJ3dySWaw4/view?usp=drive_link)**

---

## 🚀 Key Features

- **Real-Time Facial Mesh Overlay**: Renders 468 3D facial landmarks, contours, and iris mesh connections live on screen.
- **Mood & Drowsiness Analysis**: Evaluates facial blendshape categories (e.g., eye closure, brow lowering, mouth opening) to classify user state as *Attentive* or *Drowsy*.
- **Head Pose & Distraction Tracking**: Derives 3D Euler angles (Pitch, Yaw, Roll) from MediaPipe transformation matrices to detect head rotation (Looking Left, Right, Up, or Down).
- **Lip Movement & Speech Detection**: Monitors jaw and mouth opening dynamics over time to flag speaking activity.
- **Presence & Multi-User Proctoring**: Flags instances where no face is present or multiple faces enter the frame, automatically capturing evidence screenshots.
- **Real-Time Audio Alerts**: Plays immediate beep alerts when drowsiness is detected.
- **Post-Session Telemetry & PDF Reports**: Aggregates event history over time and generates graph-rich PDF session summaries (`reports/session_report.pdf`).

---

## 📁 Repository Structure

```
EDU_PULSE_CODE/
├── main.py                # Core application entry point & video processing loop
├── config.py              # Centralized directory paths and alert settings
├── face_landmarker.task   # MediaPipe Face Landmarker model asset
├── requirements.txt       # Python dependencies
├── README.md              # Project documentation
├── .gitignore             # Git exclusion rules
├── utils/
│   ├── face_analysis.py   # Facial blendshapes & head direction evaluation logic
│   ├── drawing.py         # Face mesh tesselation, contour & iris rendering
│   ├── audio_alert.py     # Cross-platform sound notification dispatch
│   ├── screenshot.py      # Automated event snapshot saver
│   └── report.py          # Telemetry graphing & ReportLab PDF builder
├── screenshots/           # Saved evidence snapshots (.jpg)
└── reports/               # Generated session PDF summaries (.pdf)
```

---

## 💡 How It Works

1. **Video Ingestion & Landmark Tracking**:
   - `main.py` initializes OpenCV webcam capture (`cv2.VideoCapture(0)`) and configures MediaPipe's `FaceLandmarker` using `face_landmarker.task`.
   - Each frame is converted to RGB format and processed by MediaPipe to yield face landmarks, facial blendshapes, and transformation matrices.

2. **Facial Feature Analysis** (`utils/face_analysis.py`):
   - **Drowsiness**: Scores `eyeClosedLeft`, `eyeClosedRight`, `browDownLeft`, `browDownRight`, `mouthOpen`, and `cheekPuff`. If drowsiness score exceeds attentiveness score, an audio alert is dispatched.
   - **Speech**: Evaluates `jawOpen1`, `mouthClose1`, `mouthFunnel1`, `mouthPucker`. Continuous lip movement exceeding 0.5s triggers a `Talking Detected` alert.
   - **Head Direction**: Extracts the top $3 \times 3$ rotation submatrix from the $4 \times 4$ transformation matrix, converts to Euler angles (yaw, pitch, roll), and flags head rotations beyond $\pm 15^\circ$.

3. **Evidence Capture & Telemetry Logging**:
   - When anomalous states occur (e.g. no face, multiple faces, distraction), `utils/screenshot.py` saves an annotated JPEG snapshot to `screenshots/`.
   - Frame state indicators are logged into `event_log` alongside epoch timestamps.

4. **PDF Report Generation** (`utils/report.py`):
   - Upon pressing `'q'`, the video feed closes, and `generate_report_pdf()` calculates event totals, plots trend graphs with Matplotlib, and packages them into a multi-page PDF (`reports/session_report.pdf`) using ReportLab.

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

## 📜 License & Acknowledgments
Built with Python, OpenCV, MediaPipe, ReportLab, and Matplotlib.
