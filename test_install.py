"""
Sanity test — run this FIRST before isl_to_speech.py.

Verifies that every dependency installed correctly and the model loads.
Does NOT touch the webcam, so you can debug install issues without
fighting macOS camera permissions.

Run:
    python test_install.py
"""

import sys


def check(name, fn):
    try:
        fn()
        print(f"  [OK]   {name}")
        return True
    except Exception as e:
        print(f"  [FAIL] {name}: {e}")
        return False


def main():
    print(f"Python: {sys.version.split()[0]}")
    print("-" * 50)

    results = []
    results.append(check("import cv2 (OpenCV)", lambda: __import__("cv2")))
    results.append(check("import mediapipe", lambda: __import__("mediapipe")))
    results.append(check("import numpy", lambda: __import__("numpy")))
    results.append(check("import pandas", lambda: __import__("pandas")))
    results.append(check("import tensorflow", lambda: __import__("tensorflow")))
    results.append(check("import pyttsx3", lambda: __import__("pyttsx3")))

    def load_model():
        from tensorflow import keras
        m = keras.models.load_model("model.h5")
        assert m is not None
    results.append(check("load model.h5", load_model))

    def tts_init():
        import pyttsx3
        engine = pyttsx3.init()
        engine.stop()
    results.append(check("pyttsx3 engine init", tts_init))

    print("-" * 50)
    if all(results):
        print("All checks passed. You can now run: python isl_to_speech.py")
    else:
        print("Some checks failed. Fix the FAIL lines above before continuing.")
        sys.exit(1)


if __name__ == "__main__":
    main()
