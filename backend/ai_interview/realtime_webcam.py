import cv2
import threading
import queue
import time
import speech_recognition as sr

# =========================
# Global Queues
# =========================
frame_queue = queue.Queue(maxsize=10)
speech_queue = queue.Queue()

# =========================
# Webcam Threads
# =========================
def capture_frames():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Cannot access webcam")
        return

    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Failed to grab frame")
            break

        if not frame_queue.full():
            frame_queue.put(frame)

        # Show live video feed
        cv2.imshow("AI Interview - Webcam", frame)

        # Exit on 'q'
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

def process_frames():
    while True:
        frame = frame_queue.get()

        # Simulated video analysis (replace with real AI later)
        print("🎥 Analyzing frame... (eye contact, stress, confidence)")

        time.sleep(0.2)  # simulate processing time

# =========================
# Audio (Speech Recognition)
# =========================
def capture_speech():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()

    print("🎤 Speak into the microphone (say 'stop interview' to end).")

    with mic as source:
        recognizer.adjust_for_ambient_noise(source)

        while True:
            try:
                audio = recognizer.listen(source, timeout=5)
                text = recognizer.recognize_google(audio)
                print(f"🗣 You said: {text}")
                speech_queue.put(text)

                if "stop interview" in text.lower():
                    print("🛑 Interview ended by user.")
                    break
            except sr.WaitTimeoutError:
                print("⏳ No speech detected...")
            except sr.UnknownValueError:
                print("🤔 Could not understand audio.")
            except sr.RequestError:
                print("⚠️ Could not reach recognition service.")

# =========================
# Main Orchestrator
# =========================
if __name__ == "__main__":
    # Start threads
    threading.Thread(target=capture_frames, daemon=True).start()
    threading.Thread(target=process_frames, daemon=True).start()
    threading.Thread(target=capture_speech, daemon=True).start()

    print("✅ AI Interview started. Press 'q' to quit video, or say 'stop interview'.")

    # Keep main thread alive
    while True:
        time.sleep(1)
