# ISL Sign-to-Speech — macOS Setup

End-to-end instructions to go from a fresh Mac to a working sign-to-speech demo.
Budget: **45–90 minutes** depending on whether Homebrew and Python are already installed.

> This works on both **Intel** and **Apple Silicon (M1/M2/M3/M4)** Macs.

---

## Step 1 — Install Homebrew (skip if you already have it)

Open **Terminal** (Spotlight → "Terminal").

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

After it finishes, follow the on-screen instructions to add Homebrew to your PATH. On Apple Silicon this usually means running the two `echo` / `eval` lines it prints.

Verify:
```bash
brew --version
```

---

## Step 2 — Install Python 3.11

Mediapipe is fussy about Python versions. **Use 3.11.** Do not use 3.12 or later — at the time of writing, mediapipe wheels for newer Python versions are inconsistent across Mac models.

```bash
brew install python@3.11
```

Verify:
```bash
python3.11 --version

# should print: Python 3.11.x
```

---

## Step 3 — Set up the project

```bash
cd ~/Desktop                      # or wherever you want it
# Unzip ISL-SignToSpeech.zip here, then:
cd ISL-SignToSpeech
```

Create a virtual environment (keeps deps isolated from your system Python):

```bash
python3.11 -m venv venv
source venv/bin/activate

```

You should now see `(venv)` at the start of your prompt. **All subsequent commands assume this venv is active.** If you open a new terminal, run `source venv/bin/activate` again first.

---

## Step 4 — Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This downloads ~600 MB and takes 5–10 minutes. Be patient.

**If tensorflow fails to install on Apple Silicon**, try this instead:
```bash
pip install tensorflow-macos tensorflow-metal
pip install mediapipe opencv-python numpy pandas pyttsx3
```

---

## Step 5 — Verify the install (no camera needed)

```bash
python test_install.py
```

You should see eight `[OK]` lines and a final "All checks passed." If anything fails, fix that line before going further — running the main script with a broken install just produces confusing errors.

Common failures and fixes:

| Error                                                 | Fix                                                            |
| ----------------------------------------------------- | -------------------------------------------------------------- |
| `ModuleNotFoundError: No module named 'tensorflow'`   | Use the Apple Silicon fallback in Step 4                       |
| `Could not find a version that satisfies mediapipe`   | You are on Python 3.12+. Re-do Step 2 with python@3.11         |
| `pyttsx3` install fails                               | `brew install espeak` then retry                               |
| Load model.h5 fails with "incompatible version"       | `pip install "tensorflow<2.16"`                                |

---

## Step 6 — Grant camera permission (macOS-specific)

macOS will refuse webcam access until you allow it explicitly.

1. Open **System Settings → Privacy & Security → Camera**.
2. Find your terminal app (Terminal, iTerm, or VS Code if you are running Python from there).
3. Toggle it **on**.
4. **Quit and reopen the terminal completely** — toggling alone is not enough, the app must restart.
5. Reactivate the venv: `source venv/bin/activate`

---

## Step 7 — Run it

```bash
python isl_to_speech.py
```

A window opens showing your webcam feed. Make an ISL letter with your hand. You should see:

- A green letter top-left with a confidence percentage
- A growing green bar (the "hold timer")
- After ~0.4 seconds of steady detection, the letter is appended to the **Buffer**
- When you remove your hand from frame for ~0.8 seconds, the buffer is spoken aloud

Controls:
- **q** — quit
- **space** — force-speak the current buffer immediately
- **c** — clear the buffer without speaking

---

## Step 8 — Reference card for the gestures

See `images/allGestures.png` (from the original repo) for what each ISL letter looks like. Print this and stick it next to your demo machine — it will save you in the viva when an evaluator asks you to spell something specific.

---

## Demo tips

- **Lighting matters.** Sit facing a window or a lamp. Backlit hands confuse Mediapipe.
- **Plain background.** A wall behind you, not a cluttered desk.
- **Practise the demo sentences in advance.** Pick 3–4 short words your team can reliably spell: "HI", "YES", "NO", "OK". Do not improvise in front of the evaluator.
- **Have a fallback.** If recognition fails on a letter, press `space` to speak what you have and move on. Better than freezing.

---

## Known limitations (be honest about these in your viva)

1. **Fingerspelling only** — this recognises individual letters, not signed words. Real ISL uses both hands and full-body gestures for most vocabulary.
2. **Static gestures only** — letters that involve motion (J, H in some dialects) are recognised by their end-pose, which is imperfect.
3. **Single hand** — set to one hand for speed; the original model was trained on single-hand data anyway.
4. **No grammar** — the system outputs whatever you spell. A B C produces "ABC", not a real word. This is expected for a fingerspelling system.

These limitations are not failings to hide — they are the natural scope of a 12-hour integration project. Stating them upfront in your report and viva shows engineering judgement.
