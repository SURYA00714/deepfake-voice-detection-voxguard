# VoxGuard AI — Deepfake Voice Detection & Acoustic Forensics

[![Python](https://img.shields.io/badge/Python-3.10%E2%80%933.13-111318?style=flat-square)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-SpecNetCNN%20CPU-111318?style=flat-square)](https://pytorch.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-11--Page%20App-111318?style=flat-square)](https://streamlit.io/)
[![Tests](https://img.shields.io/badge/Tests-12%20Passing-16A34A?style=flat-square)](tests/)

**VoxGuard AI** is a privacy-first **Acoustic Forensics & Deepfake Voice Detection** platform built with **PyTorch** and **Streamlit**. It analyzes speech recordings (`WAV`, `FLAC`, `MP3`, `OGG`, `M4A`, `AAC`) or live microphone captures using **16 kHz mono 128-bin Log-Mel spectrograms** and a 4-block 2D Convolutional Neural Network (**`SpecNetCNN`**) running deterministically on CPU with **zero audio retention** and **zero external inference APIs**.

> **Forensic Disclaimer:** Predictions are AI-generated probabilistic assessments and should not be treated as standalone legal or forensic proof. Accuracy may vary with background noise, codec compression, language, and unseen synthesis models.

---

## Verified Benchmark Performance (Fake-or-Real Held-Out Test Set)

Metrics loaded directly from [`reports/metrics.json`](reports/metrics.json):

| Metric | Value | Notes |
|---|---|---|
| **Evaluated Clips** | `4,634` | `2,264` Genuine / `2,370` Deepfake |
| **Test Accuracy** | **`92.27%`** | Held-out evaluation split |
| **Equal Error Rate (EER)** | **`5.53%`** | Operating threshold `0.2093` (`FAR 5.53%` / `FRR 5.52%`) |
| **Macro F1 Score** | **`0.9226`** | Genuine F1 `0.9256` · Deepfake F1 `0.9197` |
| **Per-Class Accuracy** | `98.32%` Genuine / `86.50%` Deepfake | Confusion matrix: `[[2226, 38], [320, 2050]]` |

---

## Key Features & 11-Page Architecture

- **Dual-Theme Design System**: Switchable **Conicorn Light Studio** (`#F2F3F6` / `#FFFFFF`) and **True AMOLED Black** (`#000000` / `#0A0A0D`) with synchronized Matplotlib charts and a left-aligned **3-line (`☰ Menu`)** navigation popover.
- **Zero-Iframe Interactive 3D Stage**: Inline WebGL headphones + multi-harmonic waveform visualizer (`Ambient`, `Human Voice`, `AI Synthesis`) rendered via `st.html(..., unsafe_allow_javascript=True)`.
- **11 Dedicated Pages**:
  1. **Home (`/`)** — 3D Acoustic Stage, key benchmarks, 3-stage pipeline overview, and module shortcuts.
  2. **Detection Studio (`/studio`)** — Upload audio or record microphone, run batched `SpecNetCNN` sliding-window inference, view verdict, waveform, Log-Mel spectrogram, segment timeline, and export JSON.
  3. **Acoustic Lab (`/lab`)** — Upload audio or use the built-in **16 kHz Signal Synthesizer** to inspect `0–1 / 1–4 / 4–8 kHz` band energy shares, spectral centroid, zero-crossing rate, RMS, and score directly with `SpecNetCNN`.
  4. **Compare Clips (`/compare`)** — Side-by-side A/B forensic verification with Log-Mel spectrograms and synthetic probability delta (`|A − B|`).
  5. **Analysis History (`/history`)** — Session-scoped SQLite audit log with delete/clear controls and CSV export.
  6. **Model Architecture (`/model`)** — Live `ModelBundle` parameter introspection, sliding-window tensor calculator, and live CPU PyTorch forward-pass benchmark.
  7. **Benchmarks (`/benchmarks`)** — Live metrics from `reports/metrics.json`, confusion matrix breakdown, ROC curve, and training history plots.
  8. **Security (`/security`)** — Container signature rules and a **Live Magic-Byte & Spoofed-Header Validator Sandbox**.
  9. **Field Guide (`/guide`)** — Threshold interpretation, vocoder artifact cues, and interactive CLI command builder.
  10. **Study Guide (`/study`)** — Full academic/engineering reference + **10-page downloadable PDF report** ([`reports/VoxGuard_Study_Guide.pdf`](reports/VoxGuard_Study_Guide.pdf)).
  11. **Cloud Deploy (`/deploy`)** — Free serverless deployment guide with custom domain & GitHub auto-deploy setup.

---

## System Pipeline

```text
Audio Upload / Mic
   │
   ▼  [app/audio_utils.py]
Magic-Byte Header Check (RIFF / fLaC / ID3 / OggS / ftyp) · <= 15 MB · 0.1s–120s · Non-silence
   │  (private temp file deleted unconditionally in finally)
   ▼  [src/features.py]
16 kHz Mono Resample → 4.0s Sliding Windows (2.0s Hop) → 128-Bin Log-Mel (128×251) → Z-Score
   │
   ▼  [src/model.py · src/predict.py]
SpecNetCNN (4× Conv2d/BN/ReLU/MaxPool + AdaptiveAvgPool2d + Linear 128→64→2) on CPU
   │
   ▼  [app/streamlit_app.py · app/history.py]
Top-K Aggregation → REAL / FAKE Verdict + Charts + Session SQLite Audit & CSV/JSON Export
```

---

## Repository Structure

```text
├── app/
│   ├── streamlit_app.py      # 11-page st.navigation entrypoint & core studio/model/security views
│   ├── components.py         # Dual-theme CSS, mobile layout rules, inline 3D WebGL stage
│   ├── pages_extra.py        # Acoustic Lab, Compare Clips, Benchmarks, Field Guide
│   ├── study_pages.py        # Study Guide, 10-page PDF generator, Cloud Deploy Guide
│   ├── audio_utils.py        # Magic-byte validation, bounds, temp-file lifecycle
│   └── history.py            # Session-scoped SQLite storage & CSV export helpers
├── src/
│   ├── config.py             # AudioConfig, FeatureConfig, TrainConfig
│   ├── features.py           # 16 kHz resampling, sliding windows, 128-bin Log-Mel DSP
│   ├── model.py              # SpecNetCNN PyTorch architecture
│   ├── predict.py            # ModelBundle loader & segment-level inference
│   ├── train.py              # Training loop with SpecAugment & best-EER checkpointing
│   └── evaluate.py           # Held-out evaluation & figure generation
├── models/
│   └── best_model.pt         # Trained SpecNetCNN checkpoint (< 2 MB)
├── reports/
│   ├── metrics.json          # Verified test metrics
│   ├── VoxGuard_Study_Guide.pdf  # Full 10-page technical report & study guide PDF
│   └── figures/              # confusion_matrix.png, roc_curve.png, training_history.png
├── tests/                    # Automated pytest suite (12 tests)
├── packages.txt              # OS dependencies (ffmpeg, libsndfile1)
└── requirements.txt          # Python dependencies
```

---

## Run Locally & Test

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

Run the test suite and CLI inference:

```bash
pytest -q
python src/predict.py --audio path/to/clip.wav --model models/best_model.pt
```

---

## Free Serverless Cloud Deployment

- **No External Database Needed**: `app/history.py` uses Python's built-in `sqlite3` in `/tmp` scoped per browser session—zero database setup or credentials required.
- **Recommended for Free Custom Domain + GitHub Auto-Deploy**: **Render Free Web Service**
  - Build Command: `pip install -r requirements.txt`
  - Start Command: `streamlit run app/streamlit_app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`
  - Add your domain under **Settings → Custom Domains** (`CNAME` → `<service>.onrender.com`) for free Let's Encrypt HTTPS.
- **Zero-Config Streamlit Subdomain (`*.streamlit.app`)**: **Streamlit Community Cloud** (`https://share.streamlit.io`) → Main file: `app/streamlit_app.py` (auto-installs `packages.txt` and `requirements.txt` on every `git push`).

---

## Hardware & Software Requirements

| Layer | Minimum | Recommended |
|---|---|---|
| **CPU** | 2-core x86_64 / ARM64 | 4+ core CPU (AVX2 / NEON) |
| **RAM** | 1.5 GB | 4 GB+ |
| **Storage** | 500 MB free | 2 GB+ |
| **Runtime & Stack** | Python 3.10–3.13, PyTorch (CPU), `librosa`, `soundfile`, `ffmpeg`, `libsndfile1`, Streamlit 1.40+, SQLite3, `pytest` | Same |

---

## Input & Output Design + Reports

- **Inputs**: `WAV`, `FLAC`, `MP3`, `OGG`, `M4A`, `AAC` (`<= 15 MB`, `0.1s–120s`, binary magic-byte verified) → normalized `(N_windows, 1, 128, 251)` float32 Log-Mel tensor batch.
- **Outputs**: `REAL` / `FAKE` verdict pill, calibrated `P(FAKE)` / `P(REAL)`, peak synthetic window timestamp, Waveform + Log-Mel + Segment Timeline charts, JSON/CSV exports, and session SQLite audit log.
- **Reports**:
  - Full 10-Page Technical Report & Study Guide: [`reports/VoxGuard_Study_Guide.pdf`](reports/VoxGuard_Study_Guide.pdf)
  - Held-Out Evaluation Report: [`reports/performance_report.md`](reports/performance_report.md)
  - Machine-Readable Metrics: [`reports/metrics.json`](reports/metrics.json)
