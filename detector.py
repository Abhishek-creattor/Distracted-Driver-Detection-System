from scipy.spatial import distance
import cv2
import numpy as np
import mediapipe as mp
from pygame import mixer
from logger import log_event

# ----------- Initialize MediaPipe -----------
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True
)

# ----------- Sound -----------
mixer.init()
drowsy_sound = "music/sleep_alert.mp3"
yawn_sound = "music/yawn_alert.mp3"
doze_sound = "music/doze_alert.mp3"

# ----------- Thresholds -----------
EYE_THRESH = 0.25
EYE_FRAME_CHECK = 20
YAWN_THRESH = 0.7
DOZE_THRESH = 25

eye_flag = 0

# ----------- Landmark Indexes (MediaPipe) -----------
LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]
MOUTH = [61, 291, 81, 178, 13, 14, 311, 402, 78, 308, 87, 317]
NOSE_TOP = 1
NOSE_TIP = 4

# ----------- Functions -----------

def euclidean(p1, p2):
    return np.linalg.norm(np.array(p1) - np.array(p2))

def eye_aspect_ratio(eye):
    A = euclidean(eye[1], eye[5])
    B = euclidean(eye[2], eye[4])
    C = euclidean(eye[0], eye[3])
    return (A + B) / (2.0 * C)

def mouth_aspect_ratio(mouth):
    A = euclidean(mouth[2], mouth[10])
    B = euclidean(mouth[3], mouth[9])
    C = euclidean(mouth[4], mouth[8])
    D = euclidean(mouth[0], mouth[1])
    return (A + B + C) / (3.0 * D)

def calculate_angle(p1, p2):
    dx = p2[0] - p1[0]
    dy = p1[1] - p2[1]
    angle = np.degrees(np.arctan2(dy, dx))
    return abs(angle - 90)

# ----------- Main Processing -----------

def process_frame(frame, email):
    global eye_flag

    h, w = frame.shape[:2]
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = face_mesh.process(rgb)

    status = "Normal"

    if results.multi_face_landmarks:
        for face_landmarks in results.multi_face_landmarks:

            def get_point(idx):
                lm = face_landmarks.landmark[idx]
                return int(lm.x * w), int(lm.y * h)

            left_eye = [get_point(i) for i in LEFT_EYE]
            right_eye = [get_point(i) for i in RIGHT_EYE]
            mouth = [get_point(i) for i in MOUTH]

            # -------- EAR --------
            ear = (eye_aspect_ratio(left_eye) + eye_aspect_ratio(right_eye)) / 2.0

            # -------- MAR --------
            mar = mouth_aspect_ratio(mouth)

            # -------- Nose Tilt --------
            nose_top = get_point(NOSE_TOP)
            nose_tip = get_point(NOSE_TIP)
            angle = calculate_angle(nose_top, nose_tip)

            # -------- Draw landmarks (optional) --------
            for p in left_eye + right_eye:
                cv2.circle(frame, p, 2, (0, 255, 0), -1)
            for p in mouth:
                cv2.circle(frame, p, 2, (255, 0, 0), -1)

            # -------- Sleep Detection --------
            if ear < EYE_THRESH:
                eye_flag += 1
                if eye_flag >= EYE_FRAME_CHECK:
                    status = "SLEEPING"
                    log_event(email, status)
                    if not mixer.music.get_busy():
                        mixer.music.load(drowsy_sound)
                        mixer.music.play()
            else:
                eye_flag = 0

            # -------- Yawning --------
            if mar > YAWN_THRESH:
                status = "YAWNING"
                log_event(email, status)
                if not mixer.music.get_busy():
                    mixer.music.load(yawn_sound)
                    mixer.music.play()

            # -------- Dozing --------
            if angle > DOZE_THRESH:
                status = "DOZING"
                log_event(email, status)
                if not mixer.music.get_busy():
                    mixer.music.load(doze_sound)
                    mixer.music.play()

            # -------- Display --------
            cv2.putText(frame, status, (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

    return frame, status