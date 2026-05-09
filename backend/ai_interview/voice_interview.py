import threading
import time
import cv2
import mediapipe as mp
import math
import pyttsx3
import speech_recognition as sr
import sys
import os
import json
import wave
import pyaudio
from openai import OpenAI
import PyPDF2
import docx

# -------------------------
# OpenAI API setup
# -------------------------
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("❌ ERROR: OPENAI_API_KEY not set.")
    sys.exit(1)

client = OpenAI(api_key=api_key)

# -------------------------
# TTS engine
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
# Speech recognizer
# -------------------------
recognizer = sr.Recognizer()
def listen_once(record_audio=False, filename=None):
    """Listen once from microphone. Optionally save audio to WAV file."""
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        print("🎤 Speak now...")
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=30)
        except sr.WaitTimeoutError:
            return ""
        if record_audio and filename:
            with open(filename, "wb") as f:
                f.write(audio.get_wav_data())
        try:
            text = recognizer.recognize_google(audio)
            print(f"✅ You said: {text}")
            return text
        except sr.UnknownValueError:
            print("❌ Could not understand.")
            speak("Sorry, I did not understand. Please continue.")
            return ""
        except sr.RequestError:
            print("⚠ Google Speech API request error.")
            speak("There was a problem with the speech service.")
            return ""

# -------------------------
# Resume parsing
# -------------------------
def extract_text_from_pdf(file_path):
    text = ""
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text

def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    text = "\n".join([p.text for p in doc.paragraphs])
    return text

def extract_resume_text(file_path):
    if file_path.lower().endswith(".pdf"):
        return extract_text_from_pdf(file_path)
    elif file_path.lower().endswith(".docx"):
        return extract_text_from_docx(file_path)
    else:
        print("❌ Unsupported file type. Use PDF or DOCX.")
        sys.exit(1)

# -------------------------
# Generate questions
# -------------------------
def generate_resume_questions(resume_text):
    prompt = f"""
You are an AI interview coach. Extract candidate's name, skills, projects, experiences.
Then generate 9 interview questions: 3 Easy, 3 Medium, 3 Hard.
"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful interview coach."},
            {"role": "user", "content": prompt + resume_text}
        ]
    )
    questions_text = response.choices[0].message.content.strip()
    questions = []
    for line in questions_text.split("\n"):
        line = line.strip()
        if line and line[0].isdigit():
            question = line.split(".", 1)[1].strip()
            questions.append(question)
    return questions

# -------------------------
# GPT feedback
# -------------------------
def get_feedback(question, answer):
    prompt = f"""
You are an AI interview coach. 
Question: "{question}" 
Answer: "{answer}" 
Give constructive feedback in 2-3 sentences with strengths and 1 improvement.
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
# Webcam behavior thread
# -------------------------
class WebcamBehaviorThread(threading.Thread):
    def _init_(self, save_video=True):
        super()._init_()
        self.cap = cv2.VideoCapture(0)
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_drawing = mp.solutions.drawing_utils
        self.face_mesh = self.mp_face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True,
                                                     min_detection_confidence=0.5,
                                                     min_tracking_confidence=0.5)
        self.attention = 0
        self.stress = 0
        self.confidence = 0
        self.running = True

        # Video writer
        self.save_video = save_video
        self.video_writer = None
        if self.save_video:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            self.video_writer = cv2.VideoWriter('interview_session.mp4', fourcc, 20.0, (width,height))

    def run(self):
        prev_time = 0
        while self.running and self.cap.isOpened():
            success, frame = self.cap.read()
            if not success:
                continue
            frame = cv2.flip(frame,1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.face_mesh.process(rgb_frame)

            if results.multi_face_landmarks:
                for face_landmarks in results.multi_face_landmarks:
                    landmarks = face_landmarks.landmark
                    self.attention = self._compute_attention(landmarks)
                    self.stress = self._compute_stress(landmarks)
                    self.confidence = self._compute_confidence(landmarks)

            cv2.putText(frame, f'Attention: {self.attention:.1f}', (10,30), cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,0,0),2)
            cv2.putText(frame, f'Stress: {self.stress:.1f}', (10,60), cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,0,255),2)
            cv2.putText(frame, f'Confidence: {self.confidence:.1f}', (10,90), cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,255,0),2)
            curr_time = time.time()
            fps = 1/(curr_time-prev_time) if prev_time!=0 else 0
            prev_time=curr_time
            cv2.putText(frame,f'FPS:{int(fps)}',(500,30),cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,255,255),2)

            cv2.imshow("Webcam Behavior", frame)
            if self.video_writer:
                self.video_writer.write(frame)
            if cv2.waitKey(1)&0xFF==ord('q'):
                self.running=False
                break
        self.cap.release()
        if self.video_writer:
            self.video_writer.release()
        cv2.destroyAllWindows()

    def _compute_attention(self, landmarks):
        def euclidean(p1,p2):
            return math.sqrt((p1[0]-p2[0])*2 + (p1[1]-p2[1])*2)
        def ear(left=True):
            points = [33,160,158,133,153,144] if left else [362,385,387,263,373,380]
            hor = euclidean((landmarks[points[0]].x, landmarks[points[0]].y),
                            (landmarks[points[3]].x, landmarks[points[3]].y))
            ver = (euclidean((landmarks[points[1]].x, landmarks[points[1]].y),
                             (landmarks[points[5]].x, landmarks[points[5]].y)) +
                   euclidean((landmarks[points[2]].x, landmarks[points[2]].y),
                             (landmarks[points[4]].x, landmarks[points[4]].y)))/2
            return ver/hor if hor!=0 else 0
        return min(max((ear(True)+ear(False))/2*10,0),10)

    def _compute_stress(self, landmarks):
        top = landmarks[13]; bottom = landmarks[14]; left = landmarks[78]; right = landmarks[308]
        vertical = math.sqrt((top.x-bottom.x)*2+(top.y-bottom.y)*2)
        horizontal = math.sqrt((left.x-right.x)*2+(left.y-right.y)*2)
        return min(max(vertical/horizontal*10,0),10) if horizontal!=0 else 0

    def _compute_confidence(self, landmarks):
        left=landmarks[234]; right=landmarks[454]; nose=landmarks[1]
        dx=right.x-left.x; dy=nose.x-(left.x+dx/2)
        return min(max(5-abs(dy*20),0),10)

# -------------------------
# Main Interview with recording
# -------------------------
def run_interview_with_recording(resume_file):
    # Start webcam thread
    webcam_thread = WebcamBehaviorThread(save_video=True)
    webcam_thread.start()

    report = {"resume_file": resume_file, "answers": []}

    intro = "Hello! Welcome to your AI mock interview. Let's begin."
    print(f"\n🤖 {intro}")
    speak(intro)

    resume_text = extract_resume_text(resume_file)
    questions = generate_resume_questions(resume_text)

    for idx, q in enumerate(questions, start=1):
        while True:
            print(f"\n❓ Interviewer: {q}")
            speak(q)
            answer_filename = f"answer_{idx}.wav"
            answer = listen_once(record_audio=True, filename=answer_filename)

            if not answer:
                speak("I didn't catch that. Please answer again.")
                continue
            if "stop" in answer.lower():
                speak("Ending interview.")
                webcam_thread.running=False
                webcam_thread.join()
                break
            if "repeat" in answer.lower():
                speak("Sure, I will repeat the question.")
                continue

            feedback = get_feedback(q, answer)
            metrics = {"attention": webcam_thread.attention,
                       "stress": webcam_thread.stress,
                       "confidence": webcam_thread.confidence}

            report["answers"].append({
                "question": q,
                "answer_text": answer,
                "answer_audio_file": answer_filename,
                "feedback": feedback,
                "metrics": metrics
            })

            print(f"💡 Feedback: {feedback} (Metrics: {metrics})")
            speak(f"Here is my feedback. {feedback}")
            break

    # Stop webcam
    webcam_thread.running=False
    webcam_thread.join()

    # Save JSON report
    with open("interview_report.json", "w") as f:
        json.dump(report, f, indent=2)
    print("✅ Interview session completed. Report saved as interview_report.json")
    speak("Interview session completed. Report saved.")

# -------------------------
# Entry point
# -------------------------
if _name=="main_":
    if len(sys.argv)<2:
        print("Usage: python voice_interview_resume.py <resume.pdf/docx>")
        sys.exit(1)
    resume_file = sys.argv[1]
    run_interview_with_recording(resume_file)  