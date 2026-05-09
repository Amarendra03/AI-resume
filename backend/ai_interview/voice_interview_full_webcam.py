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

# ===========================================
# Download DNN model if missing
# ===========================================
def ensure_dnn_models():
    if not os.path.isfile(PROTO_TXT):
        print(f"[DL] Downloading {PROTO_TXT} ...")
        urllib.request.urlretrieve(PROTO_URL, PROTO_TXT)
        print("[DL] deploy.prototxt saved.")
    if not os.path.isfile(CAFFE_MODEL):
        print(f"[DL] Downloading {CAFFE_MODEL} (this may take a few seconds)...")
        urllib.request.urlretrieve(MODEL_URL, CAFFE_MODEL)
        print("[DL] caffemodel saved.")

# ===========================================
# OpenAI client
# ===========================================
client = OpenAI(api_key=API_KEY)

# ===========================================
# TTS (thread-safe)
# ===========================================
_engine = pyttsx3.init()
_engine.setProperty('rate', 170)
_tts_lock = threading.Lock()

def speak(text: str):
    clean = re.sub(r"\|\[.?\]", "", text).strip()
    parts = re.split(r'(?<=[.!?])\s+', clean) if clean else []
    with _tts_lock:
        for sentence in parts:
            s = sentence.strip()
            if not s:
                continue
            print(f"🔊 Speaking: {s}")
            _engine.say(s)
            _engine.runAndWait()
            time.sleep(0.08)

# ===========================================
# STT helpers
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

def listen_until_keyword(is_listening_event: threading.Event,
                         timeout_s: float = None,
                         prompt: str = None) -> str:
    """
    Listens to microphone until a keyword or phrase is detected.
    Returns:
        "STOP_COMMAND" → user said stop
        "REPEAT_COMMAND" → user said repeat
        "SKIPPED" → user said "I don't know / pass"
        "START_COMMAND" → user said start
        captured text → normal candidate answer
    """
    start_time = time.time()
    is_listening_event.set()
    text_parts = []

    mic_list = sr.Microphone.list_microphone_names()
    print("🎤 Available microphones:", mic_list)

    with sr.Microphone(device_index=0) as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        if prompt:
            speak(prompt)
        print("🎤 Mic listening…")
        while True:
            if timeout_s and (time.time() - start_time) > timeout_s:
                print("⏱ Timeout reached, returning empty string.")
                break
            try:
                audio = recognizer.listen(source, timeout=None, phrase_time_limit=18.0)
            except Exception:
                continue
            chunk = _recognize_google(audio).strip()
            if not chunk:
                continue
            print("🎙 Captured audio:", chunk)
            low = chunk.lower()
            if "stop" in low:
                is_listening_event.clear()
                return "STOP_COMMAND"
            if "repeat" in low:
                is_listening_event.clear()
                return "REPEAT_COMMAND"
            if any(x in low for x in ["i don't know", "pass", "proceed to next question", "sorry i don't know"]):
                is_listening_event.clear()
                return "SKIPPED"
            if "start" in low:
                is_listening_event.clear()
                return "START_COMMAND"

            text_parts.append(chunk)
            break

    is_listening_event.clear()
    return " ".join(text_parts).strip()

# ===========================================
# Resume extraction (OCR)
# ===========================================
def extract_resume_text(file_path: str) -> str:
    text = ""
    try:
        pages = convert_from_path(file_path, dpi=300, poppler_path=POPPLER_PATH)
        for page in pages:
            page_text = pytesseract.image_to_string(page, lang='eng', config='--psm 6')
            text += page_text + "\n"
        if not text.strip():
            print("❌ OCR produced empty text.")
    except Exception as e:
        print(f"⚠ PDF OCR failed: {e}")
    return text

# ===========================================
# Question generation & parsing
# ===========================================
def generate_resume_questions(resume_text: str) -> str:
    prompt = f"""
You are an AI interview coach.
Extract candidate technical skills and projects from this resume text.
Generate 12+ interview questions categorized EXACTLY in this order and format:

EASY
1. ...
2. ...
3. ...

MEDIUM
1. ...
2. ...
3. ...

HARD
1. ...
2. ...
3. ...

HR
1. Tell me about yourself.
2. What motivates you in your work?
3. Describe a challenging situation at work and how you handled it.
4. Where do you see yourself in 5 years?
5. How do you handle conflict in a team?
6. Tell me about a time you failed and learned from it.
7. How do you prioritize tasks under pressure?
8. How do you adapt to change in a work environment?
9. What are your strengths and weaknesses?
10. Describe your ideal work culture.

Return ONLY the categories and numbered lines.
Resume Text:
{resume_text}
"""
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a concise, structured interview coach."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1600,
            temperature=0.2,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        print("⚠ OpenAI error:", e)
        # fallback
        return """EASY
1. Tell me about a recent project and your contributions.
2. Which programming languages are you most comfortable with and why?
3. How do you use version control?

MEDIUM
1. Explain a challenging bug you fixed.
2. How do you design a REST API?
3. What trade-offs did you make in a full-stack project?

HARD
1. Design a scalable architecture for a web app.
2. Outline your approach to model selection with noisy data.
3. Optimize a slow query/service.

HR
1. Tell me about yourself.
2. What motivates you in your work?
3. Describe a challenging situation at work and how you handled it.
4. Where do you see yourself in 5 years?
5. How do you handle conflict in a team?
6. Tell me about a time you failed and learned from it.
7. How do you prioritize tasks under pressure?
8. How do you adapt to change in a work environment?
9. What are your strengths and weaknesses?
10. Describe your ideal work culture.
"""

def parse_questions(block: str) -> List[str]:
    lines = [l.strip() for l in block.splitlines() if l.strip()]
    sections = {"EASY": [], "MEDIUM": [], "HARD": [], "HR": []}
    current = None
    for line in lines:
        up = line.upper()
        if up in sections.keys():
            current = up
            continue
        if current:
            m = re.match(r"^\s*(\d+)[\.)\-:]+\s*(.+)$", line)
            if m:
                q = m.group(2).strip()
                if q:
                    sections[current].append(q)
    out = []
    for cat in ["EASY","MEDIUM","HARD","HR"]:
        out.extend(sections[cat][:4] if cat!="HR" else sections[cat][:10])
    return out

def clean_for_speech(q: str) -> str:
    q = re.sub(r"^\[.?\]\s", "", q)
    q = re.sub(r"^\-+\s*", "", q)
    q = re.sub(r"^\d+[\.)\-:]+\s*", "", q)
    return q.strip()

# ===========================================
# Analyze user intent
# ===========================================
def analyze_user_intent(question: str, user_input: str) -> str:
    if any(x in user_input.lower() for x in ["i don't know","pass","proceed to next question","sorry i don't know"]):
        return "SKIPPED"
    prompt = f"""
Question asked: "{question}"
User said: "{user_input}"
Determine if the user is:
- Answering the question (return "ANSWER")
- Asking the AI something else (return "SIDE_QUESTION")
Return ONLY one of the two options.
"""
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Categorize user input as ANSWER or SIDE_QUESTION."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=10,
            temperature=0
        )
        ans = resp.choices[0].message.content.strip().upper()
        if "SIDE" in ans:
            return "SIDE_QUESTION"
        return "ANSWER"
    except Exception as e:
        print("⚠ GPT intent error:", e)
        return "ANSWER"

# ===========================================
# Generate ideal answer
# ===========================================
def generate_ideal_answer(question: str) -> str:
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role":"system","content":"You are a professional AI interview coach. Provide concise ideal answers."},
                {"role":"user","content":f"Question: {question}\nProvide an ideal answer suitable for a candidate to score 100%."}
            ],
            max_tokens=150,
            temperature=0.3
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        print("⚠ GPT ideal answer error:", e)
        return "Ideal answer not available."

# ===========================================
# Generate natural reply for side questions
# ===========================================
def generate_side_answer(user_question: str) -> str:
    return "This is out of scope / out of question."

# ===========================================
# Webcam DNN thread
# ===========================================
def webcam_loop_dnn(stop_event: threading.Event,
                    is_listening_event: threading.Event,
                    multi_face_flag: threading.Event):
    ensure_dnn_models()
    net = cv2.dnn.readNetFromCaffe(PROTO_TXT, CAFFE_MODEL)
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        print("⚠ Cannot open webcam")
        stop_event.set()
        return

    multi_streak = 0
    clear_streak = 0
    WARN_THRESHOLD = 6
    CLEAR_THRESHOLD = 14
    WARN_COOLDOWN = 8.0
    last_warn_time = 0
    warned_multi = False
    MIN_FACE_AREA = 60 * 60

    while not stop_event.is_set():
        ret, frame = cap.read()
        if not ret:
            break
        h, w = frame.shape[:2]
        blob = cv2.dnn.blobFromImage(cv2.resize(frame,(300,300)),1.0,(300,300),(104.0,177.0,123.0))
        net.setInput(blob)
        detections = net.forward()
        faces_filtered=[]

        for i in range(detections.shape[2]):
            conf=float(detections[0,0,i,2])
            if conf<0.5: continue
            box=detections[0,0,i,3:7]*np.array([w,h,w,h])
            x1,y1,x2,y2=box.astype("int")
            x1,y1,x2,y2=max(0,x1),max(0,y1),min(w-1,x2),min(h-1,y2)
            if (x2-x1)*(y2-y1)<MIN_FACE_AREA: continue
            faces_filtered.append((x1,y1,x2-x1,y2-y1,conf))

        for (x,y,fw,fh,conf) in faces_filtered:
            cv2.rectangle(frame,(x,y),(x+fw,y+fh),(0,255,0),2)
            cv2.putText(frame,f"{conf:.2f}",(x,y-6),cv2.FONT_HERSHEY_SIMPLEX,0.5,(255,255,0),1)

        if len(faces_filtered)>1:
            multi_streak+=1; clear_streak=0
        else:
            clear_streak+=1; multi_streak=0

        if multi_streak>=WARN_THRESHOLD:
            multi_face_flag.set()
            if not warned_multi or (time.time()-last_warn_time>WARN_COOLDOWN):
                speak("Warning: multiple faces detected. Score deduction applied. Ensure only candidate is visible.")
                warned_multi=True
                last_warn_time=time.time()
            if END_ON_MULTI_FACE:
                stop_event.set()
        elif clear_streak>=CLEAR_THRESHOLD:
            multi_face_flag.clear()
            warned_multi=False

        status="Listening..." if is_listening_event.is_set() else "Ready"
        cv2.putText(frame,status,(18,68),cv2.FONT_HERSHEY_SIMPLEX,0.8,(255,255,255),2)
        cv2.imshow("AI Interview (DNN) - press 'q' to quit", frame)
        if cv2.waitKey(1)&0xFF==ord('q'):
            stop_event.set()
            break

    cap.release()
    cv2.destroyAllWindows()

# ===========================================
# Main Interview Flow
# ===========================================
def run_interview(resume_pdf: str):
    resume_text = extract_resume_text(resume_pdf)
    if not resume_text.strip():
        print("❌ Cannot extract text from resume. Ending.")
        sys.exit(1)

    raw = generate_resume_questions(resume_text)
    questions = parse_questions(raw)
    if not questions:
        questions = parse_questions(generate_resume_questions(""))

    stop_event = threading.Event()
    listening_event = threading.Event()
    multi_face_flag = threading.Event()
    cam_thread = threading.Thread(target=webcam_loop_dnn,args=(stop_event,listening_event,multi_face_flag),daemon=True)
    cam_thread.start()

    speak("Welcome to your AI mock interview. Your camera is now on.")
    speak("Say 'start' when you are ready, 'stop' to exit.")

    # Wait for "start"
    while True:
        ready = listen_until_keyword(listening_event)
        if ready=="STOP_COMMAND" or stop_event.is_set():
            speak("Interview canceled. Goodbye.")
            stop_event.set()
            cam_thread.join()
            return
        elif ready=="START_COMMAND":
            speak("Great! Let's begin the interview.")
            break
        else:
            speak("I did not hear 'start'. Please say 'start' to begin.")

    transcripts=[]
    for idx,q in enumerate(questions,1):
        if stop_event.is_set(): break
        if multi_face_flag.is_set():
            speak("Please ensure only the candidate is visible before answering.")
            time.sleep(1.0)

        q_speak = clean_for_speech(q)
        repeat_count = 0
        while repeat_count<2:
            print(f"\n❓ Interviewer: {q_speak}")
            speak(q_speak)
            ans = listen_until_keyword(listening_event)
            if ans=="STOP_COMMAND":
                speak("Okay, ending the interview here.")
                stop_event.set()
                break
            if ans=="REPEAT_COMMAND":
                repeat_count+=1
                speak("Repeating the question.")
                continue

            intent = analyze_user_intent(q_speak, ans)
            if intent=="SIDE_QUESTION":
                print(f"💬 Side question detected: {ans}")
                side_answer = generate_side_answer(ans)
                speak(side_answer)
                continue

            if intent=="SKIPPED" or ans.strip()=="":
                ideal_ans = generate_ideal_answer(q_speak)
                motivational = "No worries, let's move forward!"
                speak(motivational)
                transcripts.append({"q":q_speak,"a":ideal_ans,"skipped":True})
                print(f"💡 Skipped / empty answer replaced with ideal: {ideal_ans}")
            else:
                transcripts.append({"q":q_speak,"a":ans,"skipped":False})
                print(f"💬 Candidate: {ans}")
            break
        if stop_event.is_set(): break

    # ====== Final feedback summary ======
    combined_text = "\n".join([f"Q:{t['q']} A:{t['a']}" for t in transcripts])
    summary_prompt=f"""
You are an AI interview evaluator.
Evaluate the following interview and generate a single report with these categories:
Communication, Strength, Weakness, Body language, Eye contact, Focus, Stress, Anxiety.
Score each category 1-100. Provide a concise spoken-style summary.
Interview Transcript:
{combined_text}
"""
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role":"system","content":"You are a concise interview evaluator."},{"role":"user","content":summary_prompt}],
            max_tokens=700,
            temperature=0.3
        )
        feedback=resp.choices[0].message.content.strip()
        speak("Interview concluded. Here is your feedback.")
        print("\n📝 Feedback:\n", feedback)
    except Exception as e:
        print("⚠ Feedback generation error:", e)

    stop_event.set()
    cam_thread.join()
    print("\n✅ Interview session ended.")

# ===========================================
# Entry
# ===========================================
if __name__=="__main__":
    if len(sys.argv)<2:
        print("Usage: python ai_interview.py resume.pdf")
        sys.exit(1)
    pdf_path=sys.argv[1]
    run_interview(pdf_path)
