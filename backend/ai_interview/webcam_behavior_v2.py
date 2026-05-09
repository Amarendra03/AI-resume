import os
import sys
import re
import time
import threading
from typing import List

import cv2
import numpy as np
import pyttsx3
import speech_recognition as sr
import pytesseract
from pdf2image import convert_from_path
from openai import OpenAI
import urllib.request

# ===========================================
# Config
# ===========================================
POPPLER_PATH = r"C:\poppler-25.07.0\Library\bin"
TESSE_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
END_ON_MULTI_FACE = False

API_KEY = os.getenv("OPENAI_API_KEY")
if not API_KEY:
    print("❌ ERROR: OPENAI_API_KEY not set.")
    sys.exit(1)

pytesseract.pytesseract.tesseract_cmd = TESSE_CMD

PROTO_TXT = "deploy.prototxt"
CAFFE_MODEL = "res10_300x300_ssd_iter_140000.caffemodel"
PROTO_URL = "https://raw.githubusercontent.com/opencv/opencv/master/samples/dnn/face_detector/deploy.prototxt"
MODEL_URL = "https://github.com/opencv/opencv_3rdparty/raw/dnn_samples_face_detector_20170830/res10_300x300_ssd_iter_140000.caffemodel"

def ensure_dnn_models():
    if not os.path.isfile(PROTO_TXT):
        urllib.request.urlretrieve(PROTO_URL, PROTO_TXT)
    if not os.path.isfile(CAFFE_MODEL):
        urllib.request.urlretrieve(MODEL_URL, CAFFE_MODEL)

# ===========================================
# OpenAI client
# ===========================================
client = OpenAI(api_key=API_KEY)

# ===========================================
# TTS (interruptible)
# ===========================================
_engine = pyttsx3.init()
_engine.setProperty('rate', 170)
_tts_lock = threading.Lock()
_stop_speaking = threading.Event()

def speak(text: str):
    clean = re.sub(r"\*|\[.*?\]", "", text).strip()
    parts = re.split(r'(?<=[.!?])\s+', clean) if clean else []
    with _tts_lock:
        for sentence in parts:
            if _stop_speaking.is_set():
                _engine.stop()
                _stop_speaking.clear()
                return
            _engine.say(sentence)
            _engine.runAndWait()
            time.sleep(0.05)

def stop_speaking():
    _stop_speaking.set()

# ===========================================
# STT
# ===========================================
recognizer = sr.Recognizer()
recognizer.dynamic_energy_threshold = True
recognizer.pause_threshold = 1.3
recognizer.non_speaking_duration = 0.6

def _recognize_google(audio: sr.AudioData) -> str:
    try:
        return recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as e:
        print("⚠ Google STT request error:", e)
        return ""

def listen_until_silence(is_listening_event: threading.Event,
                         max_total_s: float = 90.0,
                         chunk_limit_s: float = 15.0,
                         gap_stop_after: int = 1) -> str:
    text_parts = []
    start_time = time.time()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.6)
        gaps = 0
        is_listening_event.set()
        while (time.time() - start_time) < max_total_s:
            try:
                audio = recognizer.listen(source, timeout=None, phrase_time_limit=chunk_limit_s)
            except Exception:
                break
            stop_speaking()  # interrupt TTS if user starts speaking
            part = _recognize_google(audio).strip()
            if part:
                text_parts.append(part)
                gaps = 0
            else:
                gaps += 1
                if gaps >= gap_stop_after:
                    break
        is_listening_event.clear()
    return " ".join(text_parts).strip()

def listen_for_keyword(keyword: str,
                       is_listening_event: threading.Event,
                       prompt: str="Say 'start' when ready.",
                       timeout_s: float=None) -> bool:
    speak(prompt)
    start_t = time.time()
    while True:
        if timeout_s and (time.time() - start_t) > timeout_s:
            return False
        ans = listen_until_silence(is_listening_event, max_total_s=12.0, chunk_limit_s=6.0, gap_stop_after=1)
        if not ans:
            speak("Say 'start' when ready, or 'stop' to exit.")
            continue
        low = ans.lower()
        if "stop" in low:
            return False
        if keyword.lower() in low:
            return True
        speak("Please say 'start' to begin.")

# ===========================================
# Resume extraction
# ===========================================
def extract_resume_text(file_path: str) -> str:
    text = ""
    try:
        pages = convert_from_path(file_path, dpi=300, poppler_path=POPPLER_PATH)
        for page in pages:
            page_text = pytesseract.image_to_string(page, lang='eng', config='--psm 6')
            text += page_text + "\n"
    except Exception as e:
        print(f"⚠ PDF OCR failed: {e}")
    return text

# ===========================================
# Question generation
# ===========================================
def generate_resume_questions(resume_text: str) -> List[str]:
    prompt = f"""
Extract candidate skills and projects from this resume:
{resume_text}

Now create 3 EASY, 3 MEDIUM, 3 HARD technical interview questions.
"""
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": "You are an interview coach."},
                      {"role": "user", "content": prompt}],
            max_tokens=700
        )
        content = resp.choices[0].message.content.strip()
        return [line for line in content.split("\n") if line.strip()]
    except:
        return [
            "Tell me about your recent project.",
            "Which language do you prefer most and why?",
            "Explain how you solved a major bug.",
        ]

HR_QUESTIONS = [
    "Tell me about yourself.",
    "Why should we hire you?",
    "What are your strengths and weaknesses?",
    "Describe a time you worked in a team.",
    "Where do you see yourself in 5 years?",
    "Why do you want this job?",
    "Describe a conflict you resolved at work.",
    "How do you handle stress?",
    "What motivates you?",
    "Why are you leaving your current role?",
    "What are your salary expectations?",
    "Do you prefer leadership or individual contribution?"
]

# ===========================================
# Overall feedback
# ===========================================
def generate_overall_feedback(transcripts: List[dict]) -> str:
    combined = "\n".join([f"Q: {qa['q']}\nA: {qa['a']}" for qa in transcripts])
    prompt = f"""
You are an AI interview coach. Analyze this full interview:

{combined}

Provide:
1. An overall feedback paragraph.
2. Then assign confidence scores (1-100) for:
   - Communication
   - Strength
   - Weakness
   - Body language
   - Eye contact
   - Focus
   - Stress
   - Anxiety
"""
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": "You are a concise evaluator."},
                      {"role": "user", "content": prompt}],
            max_tokens=500
        )
        return resp.choices[0].message.content.strip()
    except:
        return "Overall: Good communication. Communication 80, Strength 75, Weakness 60, Body language 70, Eye contact 65, Focus 72, Stress 40, Anxiety 30."

# ===========================================
# Webcam thread
# ===========================================
def webcam_loop_dnn(stop_event, is_listening_event, multi_face_flag):
    ensure_dnn_models()
    net = cv2.dnn.readNetFromCaffe(PROTO_TXT, CAFFE_MODEL)
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        stop_event.set()
        return
    while not stop_event.is_set():
        ret, frame = cap.read()
        if not ret: break
        cv2.imshow("AI Interview", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            stop_event.set()
            break
    cap.release()
    cv2.destroyAllWindows()

# ===========================================
# Main
# ===========================================
def run_interview(resume_pdf: str):
    resume_text = extract_resume_text(resume_pdf)
    tech_questions = generate_resume_questions(resume_text)
    all_questions = tech_questions + HR_QUESTIONS

    stop_event = threading.Event()
    listening_event = threading.Event()
    multi_face_flag = threading.Event()
    cam_thread = threading.Thread(target=webcam_loop_dnn,
                                  args=(stop_event, listening_event, multi_face_flag),
                                  daemon=True)
    cam_thread.start()

    speak("Welcome to your AI interview. Say 'start' when ready.")
    if not listen_for_keyword("start", listening_event): 
        speak("Interview canceled.")
        return

    transcripts = []
    for q in all_questions:
        if stop_event.is_set(): break
        repeat = True
        while repeat:
            speak(q)
            answer = listen_until_silence(listening_event)
            if "repeat" in answer.lower():
                speak("Repeating the question.")
                continue
            if "stop" in answer.lower():
                stop_event.set()
                break
            if not answer.strip():
                speak("I could not hear. Let's skip.")
                break
            transcripts.append({"q": q, "a": answer})
            repeat = False

    feedback = generate_overall_feedback(transcripts)
    speak("Here is the overall feedback.")
    speak(feedback)

    with open("interview_summary.txt", "w", encoding="utf-8") as f:
        f.write(feedback)

    stop_event.set()
    cam_thread.join()
    speak("Thank you. Interview complete.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python voice_interview_full_webcam.py <resume.pdf>")
        sys.exit(1)
    pdf = sys.argv[1]
    if not os.path.isfile(pdf):
        print("❌ Resume file not found:", pdf)
        sys.exit(1)
    run_interview(pdf)
