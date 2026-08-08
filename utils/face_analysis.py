import cv2
import numpy as np
import time
from collections import deque
from utils.audio_alert import alert_manager
from utils.screenshot import save_screenshot
from config import TEMPORAL_WINDOW_SIZE, ATTENTION_WEIGHTS

# Temporal history buffers for sliding-window smoothing
drowsy_buffer = deque(maxlen=TEMPORAL_WINDOW_SIZE)
talking_buffer = deque(maxlen=TEMPORAL_WINDOW_SIZE)
distraction_buffer = deque(maxlen=TEMPORAL_WINDOW_SIZE)

lip_movement_start_time = None
lip_moving = False

def process_blendshapes(image, blendshapes, event_log):
    global lip_movement_start_time, lip_moving

    y = 20
    mood_score = {"drowsy": 0.0, "attentive": 0.0}
    lips_moving_now = False

    for category in blendshapes:
        name = category.category_name
        score = category.score

        if name in ["eyeClosedLeft", "eyeClosedRight", "browDownLeft", "browDownRight", "mouthOpen", "cheekPuff"]:
            mood_score["drowsy"] += score
        elif name in ["eyeWideLeft", "eyeWideRight", "browOuterUpLeft", "browOuterUpRight"]:
            mood_score["attentive"] += score

        if name in ["jawOpen1", "mouthClose1", "mouthFunnel1", "mouthPucker"] and score > 0.3:
            lips_moving_now = True

    # Instantaneous frame raw mood determination
    raw_drowsy = 1 if mood_score["drowsy"] > mood_score["attentive"] + 0.01 else 0
    drowsy_buffer.append(raw_drowsy)

    # Temporal smoothing: aggregate across rolling window
    smoothed_drowsy_ratio = sum(drowsy_buffer) / max(len(drowsy_buffer), 1)
    is_drowsy = smoothed_drowsy_ratio >= 0.5

    mood = "Drowsy" if is_drowsy else "Attentive"
    cv2.putText(image, f"Mood: {mood}", (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                (0, 0, 255) if is_drowsy else (0, 255, 0), 2)
    y += 30

    if is_drowsy:
        event_log["drowsiness"].append(1)
        alert_manager.trigger_alert()
    else:
        event_log["drowsiness"].append(0)

    # Talking detection with temporal window
    if lips_moving_now:
        if not lip_moving:
            lip_movement_start_time = time.time()
            lip_moving = True
        elif time.time() - lip_movement_start_time > 0.5:
            talking_buffer.append(1)
        else:
            talking_buffer.append(0)
    else:
        lip_moving = False
        lip_movement_start_time = None
        talking_buffer.append(0)

    is_talking = (sum(talking_buffer) / max(len(talking_buffer), 1)) >= 0.4
    if is_talking:
        cv2.putText(image, "!!! Talking Detected !!!", (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        event_log["talking"].append(1)
        y += 30
    else:
        event_log["talking"].append(0)

    # Calculate dynamic frame attention score
    frame_attention = 1.0
    if is_drowsy:
        frame_attention -= ATTENTION_WEIGHTS["drowsiness_penalty"]
    if is_talking:
        frame_attention -= ATTENTION_WEIGHTS["talking_penalty"]

    event_log["attention_score"].append(max(0.0, frame_attention))

    return image


def process_face_direction(image, matrix, event_log):
    matrix = np.array(matrix.data).reshape(4, 4)
    rotation_matrix = matrix[:3, :3]

    sy = np.sqrt(rotation_matrix[0, 0] ** 2 + rotation_matrix[1, 0] ** 2)
    singular = sy < 1e-6

    if not singular:
        x = np.arctan2(rotation_matrix[2, 1], rotation_matrix[2, 2])
        y = np.arctan2(-rotation_matrix[2, 0], sy)
        z = np.arctan2(rotation_matrix[1, 0], rotation_matrix[0, 0])
    else:
        x = np.arctan2(-rotation_matrix[1, 2], rotation_matrix[1, 1])
        y = np.arctan2(-rotation_matrix[2, 0], sy)
        z = 0

    pitch, yaw, roll = np.degrees([x, y, z])

    direction = "Straight"
    if yaw > 15:
        direction = "Left"
    elif yaw < -15:
        direction = "Right"
    elif pitch < -15:
        direction = "Up"
    elif pitch > 15:
        direction = "Down"

    raw_distraction = 1 if direction in ["Left", "Right", "Up"] else 0
    distraction_buffer.append(raw_distraction)

    is_distracted = (sum(distraction_buffer) / max(len(distraction_buffer), 1)) >= 0.5

    cv2.putText(image, f"Direction: {direction}", (10, 450), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

    if is_distracted:
        event_log["distraction"].append(1)
        save_screenshot(image, f"Looking_{direction}")
        # Apply distraction penalty to latest attention score
        if event_log["attention_score"]:
            event_log["attention_score"][-1] = max(0.0, event_log["attention_score"][-1] - ATTENTION_WEIGHTS["distraction_penalty"])
    else:
        event_log["distraction"].append(0)

    return image
