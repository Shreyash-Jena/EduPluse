import cv2
import time
import queue
import threading
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from config import *
from utils.drawing import draw_landmarks_on_image
from utils.face_analysis import process_blendshapes, process_face_direction
from utils.screenshot import save_screenshot
from utils.report import generate_report_pdf

event_log = {
    "timestamps": [],
    "drowsiness": [],
    "talking": [],
    "distraction": [],
    "no_face": [],
    "multiple_faces": [],
    "attention_score": []
}

class FrameProducer(threading.Thread):
    """Asynchronous thread for reading frames from webcam without blocking main loop."""
    def __init__(self, cap, frame_queue):
        super().__init__(daemon=True)
        self.cap = cap
        self.frame_queue = frame_queue
        self.running = True

    def run(self):
        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                break
            if not self.frame_queue.full():
                self.frame_queue.put(frame)
            else:
                time.sleep(0.005)

    def stop(self):
        self.running = False

def main():
    base_options = python.BaseOptions(model_asset_path='face_landmarker.task')
    options = vision.FaceLandmarkerOptions(
        base_options=base_options,
        output_face_blendshapes=True,
        output_facial_transformation_matrixes=True,
        num_faces=2)
    detector = vision.FaceLandmarker.create_from_options(options)

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Could not open webcam.")
        return

    frame_queue = queue.Queue(maxsize=3)
    producer = FrameProducer(cap, frame_queue)
    producer.start()

    print("🎥 EduPulse ver2 Attentiveness Monitor active. Press 'q' to quit.")
    
    while True:
        try:
            frame = frame_queue.get(timeout=1.0)
        except queue.Empty:
            if not producer.is_alive():
                break
            continue

        rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_image)

        try:
            detection_result = detector.detect(mp_image)
        except Exception as e:
            print(f"⚠️ Detection error: {e}")
            continue

        num_faces = len(detection_result.face_landmarks)
        event_log["timestamps"].append(int(time.time()))

        if num_faces == 0:
            cv2.putText(frame, "No faces detected", (10, 420),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            save_screenshot(frame, "no_face")
            event_log["no_face"].append(1)
            event_log["multiple_faces"].append(0)
            event_log["drowsiness"].append(0)
            event_log["talking"].append(0)
            event_log["distraction"].append(0)
            event_log["attention_score"].append(max(0.0, 1.0 - ATTENTION_WEIGHTS["no_face_penalty"]))
            annotated = rgb_image
        elif num_faces > 1:
            cv2.putText(frame, "Multiple faces detected", (10, 420),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            save_screenshot(frame, "multiple_faces")
            event_log["multiple_faces"].append(1)
            event_log["no_face"].append(0)
            event_log["drowsiness"].append(0)
            event_log["talking"].append(0)
            event_log["distraction"].append(0)
            event_log["attention_score"].append(max(0.0, 1.0 - ATTENTION_WEIGHTS["multiple_faces_penalty"]))
            annotated = rgb_image
        else:
            event_log["no_face"].append(0)
            event_log["multiple_faces"].append(0)
            
            # Annotate and analyze single face
            annotated = draw_landmarks_on_image(rgb_image, detection_result.face_landmarks)
            if detection_result.face_blendshapes:
                annotated = process_blendshapes(annotated, detection_result.face_blendshapes[0], event_log)
            if detection_result.facial_transformation_matrixes:
                annotated = process_face_direction(annotated, detection_result.facial_transformation_matrixes[0], event_log)

        # Display output feed
        bgr_image = cv2.cvtColor(annotated, cv2.COLOR_RGB2BGR)
        cv2.imshow('EduPulse Attentiveness Monitor (ver2)', bgr_image)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Cleanup
    producer.stop()
    cap.release()
    cv2.destroyAllWindows()
    generate_report_pdf(event_log)

if __name__ == "__main__":
    main()
