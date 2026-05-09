# ai_interview_full.py
import os
import sys
import re
import time
import math
import platform
import cv2
import mediapipe as mp
import speech_recognition as sr
import pyttsx3
import PyPDF2
import docx
from pdf2image import convert_from_path
import pytesseract
from openai import OpenAI
import shutil

# -------------------------
# 1. Configure OpenAI API
# -------------------------
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("❌ ERROR: OPENAI_API_KEY not set.")
    sys.exit(1)

client = OpenAI(api_key=api_key)

# -------------------------
# 2. TTS Engine
# -------------------------
engine = pyttsx3.init()
def speak(text):
    for sentence in text.split('. '):
        sentence = sentence.strip()
        if sentence:
            print(f"🔊 Speaking: {sentence}")
            engine.say(sentence)
            engine.runAndWait()

# -------------------------
# 3. Speech Recognizer
# -------------------------
recognizer = sr.Recognizer()
def listen_long():
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        recognizer.pause_threshold = 1.2
        print("🎤 Speak now...")
        try:
            audio = recognizer.listen(source, timeout=None, phrase_time_limit=None)
        except Exception as e:
            print(f"⚠️ Listening error: {e}")
            return ""
        try:
            text = recognizer.recognize_google(audio)
            print(f"✅ You said: {text}")
            return text
        except sr.UnknownValueError:
            print("❌ Could not understand.")
            speak("Sorry, I did not understand. Please continue.")
            return ""
        except sr.RequestError:
            print("⚠️ Google Speech API request error.")
            speak("There was a problem with the speech service.")
            return ""

# -------------------------
# 4. Resume Parsing (without Poppler - using PyPDF2 only)
# -------------------------
print("✅ Using PyPDF2 for PDF extraction (no Poppler needed)")

# PDF/DOCX extraction functions
def extract_text_from_pdf(file_path):
    text = ""
    try:
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"⚠️ PDF extraction failed: {e}")
    return text

def extract_text_from_scanned_pdf(file_path):
    # Fallback: OCR not available without Poppler
    print("⚠️ Scanned PDF detected but OCR disabled (no Poppler). Using basic extraction.")
    return ""

def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    return "\n".join([p.text for p in doc.paragraphs])

def extract_resume_text(file_path):
    if file_path.lower().endswith(".pdf"):
        text = extract_text_from_pdf(file_path)
        if not text.strip():
            text = extract_text_from_scanned_pdf(file_path)
        return text
    elif file_path.lower().endswith(".docx"):
        return extract_text_from_docx(file_path)
    else:
        print(f"❌ Unsupported file type: {file_path}. Use PDF or DOCX.")
        sys.exit(1)

# -------------------------
# 5. Generate Resume-based Questions
# -------------------------
def generate_resume_questions(resume_text):
    prompt = f"""
You are an AI interview coach. 
Extract candidate name, skills, projects, experiences, and engineering branch from this resume text. 
Generate 3 EASY, 3 MEDIUM, 3 HARD interview questions based on candidate's skills and branch.
Return in the format:

[EASY]
1. ...
2. ...
3. ...

[MEDIUM]
1. ...
2. ...
3. ...

[HARD]
1. ...
2. ...
3. ...

Resume Text:
{resume_text}
"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful interview coach."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content.strip()

# -------------------------
# 6. Feedback
# -------------------------
def get_feedback(question, answer):
    prompt = f"""
You are an AI interview coach. 
The interview question was: "{question}" 
The candidate answered: "{answer}" 
Give constructive feedback in 2-3 sentences. Mention strengths and one area to improve.
"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful interview coach."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content.strip()

# -------------------------
# 7. Candidate Name Extraction
# -------------------------
def extract_indian_name(resume_text):
    pattern = r'\b[A-Z][a-z]+(?:\s[A-Z][a-z]+){0,2}\b'
    matches = re.findall(pattern, resume_text)
    for match in matches:
        if match.upper() not in ["EXPERIENCE", "OBJECTIVE", "EDUCATION", "PROJECTS", "SKILLS"]:
            return match
    return "Candidate"

# -------------------------
# 8. Webcam Behavior Detection
# -------------------------
try:
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True, min_detection_confidence=0.5, min_tracking_confidence=0.5)
    WEBCAM_AVAILABLE = True
    print("✅ MediaPipe Face Mesh initialized")
except Exception as e:
    print(f"⚠️ MediaPipe initialization failed: {e}")
    print("⚠️ Continuing without webcam analysis...")
    WEBCAM_AVAILABLE = False
    face_mesh = None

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
    return metrics

# -------------------------
# 9. Main Interview Flow
# -------------------------
def run_interview(resume_file):
    resume_text = extract_resume_text(resume_file)
    if not resume_text.strip():
        print("❌ Could not extract text from resume. Check file.")
        sys.exit(1)

    candidate_name = extract_indian_name(resume_text)
    speak("Welcome to your AI mock interview. Please say your name.")
    user_name = listen_long()
    if user_name.strip():
        candidate_name = user_name.strip()

    # Start with standard questions first
    standard_questions = [
        "Tell me about yourself.",
        "Why do you want to work at our company?",
        "What is your biggest strength?",
        "What is your biggest weakness?",
        "Where do you see yourself in 5 years?"
    ]
    questions = standard_questions.copy()
    
    # Then add resume-based questions
    questions_text = generate_resume_questions(resume_text)
    categories = ["EASY","MEDIUM","HARD"]
    current_cat = None
    for line in questions_text.split("\n"):
        line = line.strip()
        if any(cat in line.upper() for cat in categories):
            current_cat = line.upper()
        elif line and current_cat:
            questions.append(f"[{current_cat}] {line}")

    # Start webcam (if available)
    cap = None
    if WEBCAM_AVAILABLE:
        try:
            cap = cv2.VideoCapture(0)
            if cap.isOpened():
                print("📹 Webcam started. Press 'q' to quit anytime.")
            else:
                print("⚠️ Webcam not available. Continuing without video...")
                cap = None
        except Exception as e:
            print(f"⚠️ Webcam error: {e}. Continuing without video...")
            cap = None
    else:
        print("⚠️ Webcam features disabled. Continuing with audio only...")

    for q in questions:
        speak(q)
        print(f"\n❓ Interviewer: {q}")
        answer = listen_long()
        feedback = get_feedback(q, answer)
        print(f"💡 Feedback: {feedback}")
        speak(f"Here is my feedback. {feedback}")

        # Collect webcam metrics if available
        if cap and cap.isOpened():
            start_time = time.time()
            while time.time() - start_time < 3:
                ret, frame = cap.read()
                if not ret:
                    continue
                metrics = get_behavior_metrics(frame)
                cv2.putText(frame,f'Attention:{metrics["attention"]:.1f}',(10,30),
                            cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,0,0),2)
                cv2.putText(frame,f'Stress:{metrics["stress"]:.1f}',(10,60),
                            cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,0,255),2)
                cv2.putText(frame,f'Confidence:{metrics["confidence"]:.1f}',(10,90),
                            cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,255,0),2)
                cv2.imshow("Behavior Metrics", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

    if cap:
        cap.release()
        cv2.destroyAllWindows()

# -------------------------
# 10. Entry point
# -------------------------
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ai_interview_full.py <resume.pdf/docx>")
        sys.exit(1)
    resume_file = sys.argv[1]
    run_interview(resume_file)
