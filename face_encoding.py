import face_recognition_models  # 🔥 ADD THIS LINE (VERY IMPORTANT)
import face_recognition
import cv2

def get_face_encoding(frame):
    """
    Input: frame (OpenCV BGR image)
    Output: 128-d face encoding vector or None if no face detected
    """
    if frame is None:
        return None

    # BGR → RGB
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Detect faces
    face_locations = face_recognition.face_locations(rgb)

    if len(face_locations) == 0:
        return None  # Face detect pannala

    # Get face encodings
    encodings = face_recognition.face_encodings(
        rgb, known_face_locations=face_locations
    )

    if len(encodings) == 0:
        return None  # Safety check

    # Return first face encoding
    return encodings[0]