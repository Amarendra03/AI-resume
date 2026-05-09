# Continuously running webcam behavior in interview
import cv2
import mediapipe as mp
import math
import time

mp_face_mesh = mp.solutions.face_mesh
mp_drawing = mp.solutions.drawing_utils
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

def euclidean_distance(p1, p2):
    return math.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)

def eye_aspect_ratio(landmarks, left=True):
    points = [33,160,158,133,153,144] if left else [362,385,387,263,373,380]
    hor = euclidean_distance((landmarks[points[0]].x, landmarks[points[0]].y),
                             (landmarks[points[3]].x, landmarks[points[3]].y))
    ver = (euclidean_distance((landmarks[points[1]].x, landmarks[points[1]].y),
                              (landmarks[points[5]].x, landmarks[points[5]].y)) +
           euclidean_distance((landmarks[points[2]].x, landmarks[points[2]].y),
                              (landmarks[points[4]].x, landmarks[points[4]].y)))/2
    return ver/hor if hor!=0 else 0

def mouth_open_ratio(landmarks):
    top, bottom = landmarks[13], landmarks[14]
    left, right = landmarks[78], landmarks[308]
    ver = euclidean_distance((top.x,top.y),(bottom.x,bottom.y))
    hor = euclidean_distance((left.x,left.y),(right.x,right.y))
    return ver/hor if hor!=0 else 0

def head_orientation(landmarks):
    left, right, nose = landmarks[234], landmarks[454], landmarks[1]
    dx = right.x - left.x
    dy = nose.x - (left.x + dx/2)
    return dy

def get_behavior_metrics(frame):
    metrics = {"attention":0,"stress":0,"confidence":0}
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb_frame)
    if results.multi_face_landmarks:
        landmarks = results.multi_face_landmarks[0].landmark
        avg_ear = (eye_aspect_ratio(landmarks, True)+eye_aspect_ratio(landmarks, False))/2
        metrics["attention"] = min(max(avg_ear*10,0),10)
        metrics["stress"] = min(max(mouth_open_ratio(landmarks)*10,0),10)
        metrics["confidence"] = min(max(5-abs(head_orientation(landmarks)*20),0),10)

        # Draw landmarks on frame
        mp_drawing.draw_landmarks(
            frame, results.multi_face_landmarks[0],
            mp_face_mesh.FACEMESH_TESSELATION
        )

    return metrics

def start_interview_webcam():
    cap = cv2.VideoCapture(0)
    print("📹 Webcam running. Press 'q' to quit anytime.")
    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        metrics = get_behavior_metrics(frame)
        cv2.putText(frame,f'Attention: {metrics["attention"]:.1f}',(10,30),cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,0,0),2)
        cv2.putText(frame,f'Stress: {metrics["stress"]:.1f}',(10,60),cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,0,255),2)
        cv2.putText(frame,f'Confidence: {metrics["confidence"]:.1f}',(10,90),cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,255,0),2)
        cv2.imshow("Behavior Metrics", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

# Example: Run webcam alongside interview questions
if __name__ == "__main__":
    import threading

    # Start webcam in separate thread
    webcam_thread = threading.Thread(target=start_interview_webcam, daemon=True)
    webcam_thread.start()

    # Meanwhile, you can run your voice interview questions
    # Example:
    questions = ["Tell me about yourself.", "Why do you want to work at our company?"]
    import pyttsx3, time
    engine = pyttsx3.init()
    for q in questions:
        print(f"❓ {q}")
        engine.say(q)
        engine.runAndWait()
        time.sleep(5)  # simulate answering time
