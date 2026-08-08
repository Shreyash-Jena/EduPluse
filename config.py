import os

# Directories
SCREENSHOT_DIR = "screenshots"
REPORT_DIR = "reports"

# Ensure directories exist
os.makedirs(SCREENSHOT_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

# Audio alert settings
BEEP_FREQ = 500  # in Hz
BEEP_DURATION = 500  # in milliseconds
BEEP_COOLDOWN_SEC = 3.0  # minimum seconds between alert beeps

# Temporal smoothing settings
TEMPORAL_WINDOW_SIZE = 15  # rolling frame window size (~0.5s at 30 FPS)

# Attention scoring parameters (weights for dynamic calculation)
ATTENTION_WEIGHTS = {
    "drowsiness_penalty": 0.4,
    "talking_penalty": 0.2,
    "distraction_penalty": 0.3,
    "no_face_penalty": 0.5,
    "multiple_faces_penalty": 0.4
}

