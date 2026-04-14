"""
face_recognition_module.py - FINAL FIX (MAX DETECTION)
"""

import cv2
import mediapipe as mp

# -----------------------------
# Mediapipe Face Detection Setup
# -----------------------------
mp_face_detection = mp.solutions.face_detection
mp_drawing = mp.solutions.drawing_utils

# Create a FaceDetection object
face_detector = mp_face_detection.FaceDetection(
    model_selection=1,             # 0 = short range, 1 = full range
    min_detection_confidence=0.2   # Lower = easier detection, higher = more accurate
)

# -----------------------------
# Process each frame and detect faces
# -----------------------------
def process_frame(frame):
    # Mirror the frame (optional)
    frame = cv2.flip(frame, 1)

    # Improve brightness automatically
    frame = cv2.convertScaleAbs(frame, alpha=1.2, beta=30)

    # Convert to RGB for Mediapipe
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_detector.process(rgb)

    faces = []

    if results.detections:
        for detection in results.detections:
            bbox = detection.location_data.relative_bounding_box
            h, w, _ = frame.shape

            x = int(bbox.xmin * w)
            y = int(bbox.ymin * h)
            width = int(bbox.width * w)
            height = int(bbox.height * h)

            # Avoid negative coordinates
            x = max(0, x)
            y = max(0, y)

            faces.append((x, y, width, height))

            # Draw bounding box (optional)
            mp_drawing.draw_detection(frame, detection)

    return faces, frame

# -----------------------------
# Test camera function
# -----------------------------
def test_camera():
    for index in [0, 1, 2]:
        cap = cv2.VideoCapture(index)

        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()

            if ret:
                print(f"Camera working on index {index} ✅")
                return True, index

    print("No camera detected ❌")
    return False, -1

# -----------------------------
# Quick test
# -----------------------------
if __name__ == "__main__":
    cam_ok, cam_index = test_camera()
    if cam_ok:
        cap = cv2.VideoCapture(cam_index)
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            faces, annotated_frame = process_frame(frame)
            cv2.imshow("Face Detection", annotated_frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        cap.release()
        cv2.destroyAllWindows()