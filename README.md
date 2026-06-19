# ISL Sign-to-Speech (Camera → Voice)

The "camera reads sign language and speaks it" half of a bidirectional sign-language robotic hand project.

## Quick start

1. Read `SETUP_MAC.md` and follow it top to bottom.
2. Run `python test_install.py` — fix any errors before continuing.
3. Run `python isl_to_speech.py`.

## What this does

- Captures webcam video.
- Uses MediaPipe Hands to extract 21 hand-landmark coordinates per frame.
- Feeds normalised landmarks into a feedforward neural network (`model.h5`) that classifies them as one of 35 ISL fingerspelling signs (A–Z, 1–9).
- Buffers letters into words using a "hold to confirm" pattern (~0.4 s steady = letter locked in).
- Speaks the completed word aloud using offline TTS when the user removes their hand from frame.

## What this does NOT do

- Does not recognise word-level signs (only fingerspelling).
- Does not control the robotic hand (that is the **speech-to-sign** side of the project — see the sibling module).
- Does not need internet — TTS runs locally via `pyttsx3`.

## Files

```
ISL-SignToSpeech/
├── isl_to_speech.py              ← main script (our extension)
├── test_install.py               ← run this first
├── requirements.txt              ← deps
├── model.h5                      ← pre-trained classifier (from original repo)
├── keypoint.csv                  ← landmark dataset (reference only)
├── dataset_keypoint_generation.py← reference only
├── ISL_classifier.ipynb          ← reference only — how the model was trained
├── images/                       ← gesture reference images
├── SETUP_MAC.md                  ← step-by-step Mac setup
├── ATTRIBUTION.md                ← academic-integrity attribution
├── README.md                     ← this file
└── README_ORIGINAL.md            ← preserved from upstream repo
```

## Credit

See `ATTRIBUTION.md`. The detection model and landmark pipeline are from Maitree Varia's [Indian-Sign-Language-Detection](https://github.com/MaitreeVaria/Indian-Sign-Language-Detection). Word buffering, TTS integration, HUD, and tooling are our own work.
