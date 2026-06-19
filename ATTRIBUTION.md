# Attribution

This sub-module integrates and extends an open-source project.

## Original work

**Repository:** [Indian-Sign-Language-Detection](https://github.com/MaitreeVaria/Indian-Sign-Language-Detection)
**Author:** Maitree Varia (GitHub: `@MaitreeVaria`)
**Accessed:** May 2026

Files used as-is from the original repository:
- `model.h5` — trained classifier (kept unchanged)
- `keypoint.csv` — landmark dataset (kept unchanged, included for reference)
- `dataset_keypoint_generation.py` — dataset preprocessing utility (kept unchanged)
- `ISL_classifier.ipynb` — training notebook (kept unchanged, for transparency)
- `images/` — gesture reference images
- `README_ORIGINAL.md` — the original repo's README

## Our modifications and additions

Files written by our team for this project:

| File                  | Purpose                                                  |
| --------------------- | -------------------------------------------------------- |
| `isl_to_speech.py`    | New main script. Adds word buffering, hold-to-confirm logic, on-screen HUD, and text-to-speech output (via pyttsx3) on top of the original detection pipeline. |
| `requirements.txt`    | Rewritten cleanly. The original file was saved in UTF-16 with malformed spacing and would not install. Versions were also loosened to install on modern macOS. |
| `test_install.py`     | Sanity-check script we wrote to verify the environment before running the demo. |
| `SETUP_MAC.md`        | Our setup guide.                                         |
| `ATTRIBUTION.md`      | This file.                                               |

## Specifically what we did NOT do

- We did not train or retrain the ISL classifier model. `model.h5` is used as released.
- We did not modify the landmark preprocessing logic — `calc_landmark_list` and `pre_process_landmark` in `isl_to_speech.py` are copied verbatim from the original `isl_detection.py`, with the source clearly noted in the file's docstring.

## License

The original repository does not include an explicit licence file. We have contacted [or: we acknowledge that we use] the code under fair-use academic terms, with full attribution as above. If the original author objects, we will remove this component from the final submission.

> **Action item for your team:** open an issue on the original repo politely asking the author to confirm permission for academic use, and screenshot the response. This is belt-and-braces protection for your viva.
