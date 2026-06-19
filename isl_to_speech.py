"""
ISL Sign-to-Speech
------------------
Reads Indian Sign Language fingerspelling from the webcam and speaks the
recognised word aloud.

Adapted from: https://github.com/MaitreeVaria/Indian-Sign-Language-Detection
Original author: Maitree Varia
Modifications by: [TEAM NAME] for [COLLEGE / COURSE], 2026

Changes from the original `isl_detection.py`:
  1. Word buffering — a letter is only "locked in" after it has been held
     steady for HOLD_FRAMES consecutive frames. Prevents single-frame noise
     from polluting the output.
  2. Text-to-speech — completed words (terminated by holding "SPACE" gesture,
     i.e. removing the hand from frame for SPACE_FRAMES) are spoken aloud
     using pyttsx3, which runs offline.
  3. On-screen HUD — shows the current letter, the locked-in buffer, and the
     last spoken word.
  4. max_num_hands set to 1 (model is single-hand; saves compute).
  5. Honours the README — pressing 'q' exits cleanly.

Run:
    python isl_to_speech.py

Controls:
    q       Quit
    SPACE   Force-speak the current buffer (also auto-speaks when hand leaves frame)
    c       Clear the current buffer without speaking
"""

import copy
import itertools
import string
import threading
import time

import cv2
import mediapipe as mp
import numpy as np
import pandas as pd
import pyttsx3
from tensorflow import keras

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
MODEL_PATH = "model.h5"
HOLD_FRAMES = 12          # frames a letter must be steady before locking in (~0.4s at 30fps)
SPACE_FRAMES = 25         # frames with no hand before auto-speaking the buffer (~0.8s)
MIN_CONFIDENCE = 0.70     # ignore predictions below this confidence
TTS_RATE = 160            # speech speed (words per minute)

# ---------------------------------------------------------------------------
# Label map — must match the order the model was trained in.
# Original training order: digits 1-9, then A-Z.
# ---------------------------------------------------------------------------
alphabet = ['1', '2', '3', '4', '5', '6', '7', '8', '9']
alphabet += list(string.ascii_uppercase)


# ---------------------------------------------------------------------------
# Text-to-speech — runs on a background thread so it never blocks the webcam loop.
# ---------------------------------------------------------------------------
class Speaker:
    def __init__(self, rate=TTS_RATE):
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", rate)
        self._lock = threading.Lock()

    def say(self, text):
        if not text:
            return
        # Run in a thread so the webcam loop is not blocked while speech plays.
        t = threading.Thread(target=self._say_blocking, args=(text,), daemon=True)
        t.start()

    def _say_blocking(self, text):
        with self._lock:  # serialise speech so words do not overlap
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except RuntimeError:
                # pyttsx3 can grumble if called too rapidly; ignore.
                pass


# ---------------------------------------------------------------------------
# Landmark helpers — copied verbatim from the original repo.
# ---------------------------------------------------------------------------
def calc_landmark_list(image, landmarks):
    image_width, image_height = image.shape[1], image.shape[0]
    landmark_point = []
    for _, landmark in enumerate(landmarks.landmark):
        landmark_x = min(int(landmark.x * image_width), image_width - 1)
        landmark_y = min(int(landmark.y * image_height), image_height - 1)
        landmark_point.append([landmark_x, landmark_y])
    return landmark_point


def pre_process_landmark(landmark_list):
    temp_landmark_list = copy.deepcopy(landmark_list)
    base_x, base_y = 0, 0
    for index, landmark_point in enumerate(temp_landmark_list):
        if index == 0:
            base_x, base_y = landmark_point[0], landmark_point[1]
        temp_landmark_list[index][0] -= base_x
        temp_landmark_list[index][1] -= base_y
    temp_landmark_list = list(itertools.chain.from_iterable(temp_landmark_list))
    max_value = max(list(map(abs, temp_landmark_list)))
    if max_value == 0:
        return temp_landmark_list
    return [n / max_value for n in temp_landmark_list]


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------
def main():
    print("Loading model...")
    model = keras.models.load_model(MODEL_PATH)
    print("Model loaded.")

    speaker = Speaker()

    mp_drawing = mp.solutions.drawing_utils
    mp_drawing_styles = mp.solutions.drawing_styles
    mp_hands = mp.solutions.hands

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: Could not open webcam. On macOS, grant camera permission "
              "to your terminal in System Settings → Privacy & Security → Camera.")
        return

    # State for word buffering
    current_letter = ""
    streak_count = 0
    no_hand_count = 0
    buffer = ""
    last_spoken = ""

    with mp_hands.Hands(
        model_complexity=0,
        max_num_hands=1,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    ) as hands:
        while cap.isOpened():
            success, image = cap.read()
            if not success:
                print("Ignoring empty camera frame.")
                continue

            image = cv2.flip(image, 1)
            image.flags.writeable = False
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = hands.process(image_rgb)
            image.flags.writeable = True

            predicted_letter = None
            confidence = 0.0

            if results.multi_hand_landmarks:
                no_hand_count = 0
                hand_landmarks = results.multi_hand_landmarks[0]
                landmark_list = calc_landmark_list(image, hand_landmarks)
                pre_processed = pre_process_landmark(landmark_list)

                mp_drawing.draw_landmarks(
                    image,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing_styles.get_default_hand_landmarks_style(),
                    mp_drawing_styles.get_default_hand_connections_style(),
                )

                df = pd.DataFrame(pre_processed).transpose()
                predictions = model.predict(df, verbose=0)[0]
                top_idx = int(np.argmax(predictions))
                confidence = float(predictions[top_idx])
                if confidence >= MIN_CONFIDENCE:
                    predicted_letter = alphabet[top_idx]

                # Streak logic: same letter for HOLD_FRAMES locks it in.
                if predicted_letter is not None and predicted_letter == current_letter:
                    streak_count += 1
                else:
                    current_letter = predicted_letter
                    streak_count = 1 if predicted_letter else 0

                if streak_count == HOLD_FRAMES and predicted_letter is not None:
                    buffer += predicted_letter
                    print(f"Locked in: {predicted_letter}  |  buffer: {buffer}")

            else:
                # No hand visible.
                no_hand_count += 1
                current_letter = ""
                streak_count = 0
                if no_hand_count == SPACE_FRAMES and buffer:
                    last_spoken = buffer
                    print(f"Speaking: {buffer}")
                    speaker.say(buffer)
                    buffer = ""

            # ---- HUD ----
            draw_hud(image, current_letter, confidence, streak_count, buffer, last_spoken)

            cv2.imshow("ISL Sign-to-Speech", image)

            key = cv2.waitKey(5) & 0xFF
            if key == ord("q") or key == 27:  # q or Esc
                break
            elif key == ord(" "):  # force-speak
                if buffer:
                    last_spoken = buffer
                    speaker.say(buffer)
                    buffer = ""
            elif key == ord("c"):  # clear buffer
                buffer = ""
                print("Buffer cleared.")

    cap.release()
    cv2.destroyAllWindows()


def draw_hud(image, current_letter, confidence, streak, buffer, last_spoken):
    h, w = image.shape[:2]
    # Translucent strip across the top
    overlay = image.copy()
    cv2.rectangle(overlay, (0, 0), (w, 90), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.55, image, 0.45, 0, image)

    if current_letter:
        progress = min(streak / HOLD_FRAMES, 1.0)
        bar_w = int(200 * progress)
        cv2.rectangle(image, (20, 70), (220, 80), (80, 80, 80), -1)
        cv2.rectangle(image, (20, 70), (20 + bar_w, 80), (0, 255, 0), -1)
        cv2.putText(image, f"{current_letter}  ({confidence:.0%})",
                    (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 2)
    else:
        cv2.putText(image, "—", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (180, 180, 180), 2)

    cv2.putText(image, f"Buffer: {buffer}", (260, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(image, f"Last: {last_spoken}", (260, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)

    cv2.putText(image, "q: quit   space: speak   c: clear",
                (20, h - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (220, 220, 220), 1)


if __name__ == "__main__":
    main()
