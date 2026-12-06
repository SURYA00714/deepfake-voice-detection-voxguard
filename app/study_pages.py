"""
Dedicated Study Guide & Serverless Free Cloud Deployment Guide pages for VoxGuard.
"""
from __future__ import annotations

import streamlit as st


def render_study_guide_page() -> None:
    st.markdown(
        """
        <div class="section-header" style="margin-top:0.2rem;">
            <div class="section-kicker">Academic &amp; Engineering Reference · Study Guide</div>
            <h2 class="section-title">Complete System Study Guide &amp; Architecture Specification</h2>
            <p class="section-sub">Detailed word-by-word glossary, objectives, existing vs. proposed system analysis, hardware/software requirements, and input/output designs.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("1. Project Objectives")
    st.markdown(
        """
        <div class="grid-3">
            <div class="ed-card">
                <div class="ed-kicker">Objective 01 · Forensics</div>
                <div class="ed-title">Accurate Spoof Detection</div>
                <div class="ed-body">Distinguish genuine human speech from AI-synthesized (TTS / Voice Conversion) audio using 128-bin Log-Mel spectrograms and <code>SpecNetCNN</code>.</div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">Objective 02 · Privacy</div>
                <div class="ed-title">Zero Audio Retention</div>
                <div class="ed-body">Decode uploads inside isolated temporary files deleted immediately in a <code>finally</code> block; retain only non-sensitive metadata in session SQLite.</div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">Objective 03 · Accessibility</div>
                <div class="ed-title">CPU-First Portability</div>
                <div class="ed-body">Run deterministic PyTorch inference on standard CPUs with zero paid GPU APIs, enabling free serverless deployment.</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("2. Existing System vs. Proposed System")
    st.table(
        [
            {"Dimension": "Feature Representation", "Existing Systems": "Raw 1D waveforms or MFCCs that lose high-frequency vocoder phase cues", "Proposed VoxGuard System": "128-bin Log-Mel spectrograms (20–8,000 Hz) with per-clip Z-score normalization"},
            {"Dimension": "Long-Clip Handling", "Existing Systems": "Truncates clips to fixed 2–4s, missing spliced deepfake segments", "Proposed VoxGuard System": "4.0s sliding windows (2.0s hop) with batched CPU inference & Top-K aggregation"},
            {"Dimension": "Upload Security", "Existing Systems": "Trusts file extensions (.wav/.mp3), vulnerable to disguised payloads", "Proposed VoxGuard System": "Binary magic-byte signature verification, size/duration/silence bounds, instant unlink"},
            {"Dimension": "Deployment & Cost", "Existing Systems": "Requires GPU servers or external cloud APIs with audio privacy risks", "Proposed VoxGuard System": "Lightweight 4-block SpecNetCNN running locally on CPU with zero external API calls"},
        ]
    )

    st.subheader("3. Word-by-Word Technical Glossary")
    st.table(
        [
            {"Term": "Deepfake Voice", "Meaning & Role in VoxGuard": "Synthetic speech generated via Text-to-Speech (TTS) or Voice Conversion (VC) neural networks."},
            {"Term": "Sample Rate (16 kHz)", "Meaning & Role in VoxGuard": "16,000 amplitude samples per second; gives an 8 kHz Nyquist ceiling covering human speech formants."},
            {"Term": "STFT", "Meaning & Role in VoxGuard": "Short-Time Fourier Transform (n_fft=1024, hop=256); converts time-domain audio into time-frequency frames."},
            {"Term": "Mel Filterbank (128 bins)", "Meaning & Role in VoxGuard": "Perceptually spaced frequency bands emphasizing speech harmonics and exposing vocoder cutoff artifacts."},
            {"Term": "Log-Mel Spectrogram", "Meaning & Role in VoxGuard": "Log-compressed Mel power matrix (128 × 251) used as the 2D image-like input to SpecNetCNN."},
            {"Term": "Z-Score Normalization", "Meaning & Role in VoxGuard": "(X − μ) / (σ + 1e-6) per window; removes microphone gain and recording volume bias."},
            {"Term": "Sliding Window", "Meaning & Role in VoxGuard": "Slices long clips into overlapping 4.0s chunks (2.0s hop) so localized splices are detected."},
            {"Term": "Conv2d / BatchNorm2d", "Meaning & Role in VoxGuard": "2D convolutional filters + batch normalization extracting local spectral edges and harmonic smoothness."},
            {"Term": "AdaptiveAvgPool2d", "Meaning & Role in VoxGuard": "Pools each feature map channel to 1×1 before the linear classifier head, keeping parameter count compact."},
            {"Term": "Softmax", "Meaning & Role in VoxGuard": "Converts raw 2-class logits into calibrated P(Genuine) and P(Deepfake) probabilities summing to 1.0."},
            {"Term": "EER (Equal Error Rate)", "Meaning & Role in VoxGuard": "Operating point where False Acceptance Rate (FAR) equals False Rejection Rate (FRR); 5.53% on held-out test."},
            {"Term": "Magic-Byte Check", "Meaning & Role in VoxGuard": "Inspects raw file header bytes (RIFF, fLaC, ID3, OggS, ftyp) rather than trusting file extensions."},
        ]
    )

    st.subheader("4. End-to-End Working & Architecture Flow")
    st.markdown(
        """
        1. **Stage 1 — Ingestion Guard (`app/audio_utils.py`)**: Sanitizes filename, enforces `<= 15 MB`, checks binary magic bytes, writes to private temp file, decodes mono audio, verifies `0.1s–120s` duration and non-silence, and deletes the temp file in `finally`.
        2. **Stage 2 — DSP Feature Extraction (`src/features.py`)**: Resamples to `16,000 Hz` mono, slices into `4.0s` (`64,000` samples) windows with `2.0s` hop, computes `128`-bin Log-Mel spectrograms (`top_db=80.0`), and applies Z-score normalization.
        3. **Stage 3 — `SpecNetCNN` Inference (`src/model.py`, `src/predict.py`)**: 4 convolutional blocks (`32 → 64 → 128 → 128` channels, `3×3` kernels, `BatchNorm2d`, `ReLU`, `MaxPool2d(2)`, `Dropout2d(0.3)`) + `AdaptiveAvgPool2d(1)` + `Linear(128→64→2)` run in `torch.inference_mode()` on CPU.
        4. **Stage 4 — Aggregation & Audit (`app/history.py`)**: Aggregates segment probabilities via Top-K mean (`k <= 3`), renders waveform + Log-Mel + timeline charts, and logs non-sensitive metadata to session-scoped SQLite with CSV/JSON export.
        """
    )

    st.subheader("5. Hardware & Software Requirements")
    c_hw, c_sw = st.columns(2)
    with c_hw:
        st.markdown("**Hardware Requirements**")
        st.table(
            [
                {"Component": "Processor", "Minimum": "2-core x86_64 / ARM64 CPU", "Recommended": "4+ core CPU (AVX2 / NEON)"},
                {"Component": "Memory (RAM)", "Minimum": "1.5 GB", "Recommended": "4 GB+"},
                {"Component": "Storage", "Minimum": "500 MB free", "Recommended": "2 GB+ (datasets/logs)"},
                {"Component": "Audio I/O", "Minimum": "Browser file upload", "Recommended": "Microphone for live capture"},
            ]
        )
    with c_sw:
        st.markdown("**Software Requirements**")
        st.table(
            [
                {"Layer": "Runtime", "Specification": "Python 3.10 – 3.13"},
                {"Layer": "ML Engine", "Specification": "PyTorch (CPU) + NumPy"},
                {"Layer": "Audio DSP", "Specification": "librosa, soundfile, ffmpeg / libsndfile1"},
                {"Layer": "Web & Storage", "Specification": "Streamlit 1.40+, Matplotlib, SQLite3, pytest"},
            ]
        )

    st.subheader("6. Input & Output Designs")
    st.table(
        [
            {"Direction": "Input", "Artifact / Schema": "Audio Upload or Mic Capture", "Details": "WAV, FLAC, MP3, OGG, M4A, AAC · 0.1s–120s · <= 15 MB · Magic-byte verified"},
            {"Direction": "Internal Tensor", "Artifact / Schema": "Log-Mel Batch", "Details": "Float32 tensor of shape (N_windows, 1, 128, 251) normalized per window"},
            {"Direction": "Output (UI)", "Artifact / Schema": "Forensic Verdict & Charts", "Details": "REAL / FAKE badge, P(FAKE), P(REAL), peak window timestamp, waveform, Log-Mel & timeline"},
            {"Direction": "Output (Export)", "Artifact / Schema": "JSON / CSV / SQLite", "Details": "Session-scoped SQLite rows + downloadable CSV audit log and per-clip JSON report"},
        ]
    )


def render_deploy_guide_page() -> None:
    st.markdown(
        """
        <div class="section-header" style="margin-top:0.2rem;">
            <div class="section-kicker">Cloud Operations · Free Serverless Deployment</div>
            <h2 class="section-title">Serverless &amp; Free Cloud Deployment Guide</h2>
            <p class="section-sub">Deploy VoxGuard at zero cost on Streamlit Community Cloud, Hugging Face Spaces, or Render Free Tier using CPU-only PyTorch.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("1. Pre-Deployment Checklist (Included in Repo)")
    st.table(
        [
            {"File": "requirements.txt", "Purpose": "Pins CPU-friendly Streamlit, PyTorch, librosa, soundfile, numpy, matplotlib"},
            {"File": "packages.txt", "Purpose": "Installs OS audio codecs (ffmpeg, libsndfile1) on Debian/Ubuntu cloud runners"},
            {"File": "models/best_model.pt", "Purpose": "Trained SpecNetCNN checkpoint (< 2 MB, fits directly in Git without Git LFS)"},
            {"File": "app/streamlit_app.py", "Purpose": "Main entrypoint configured with @st.cache_resource CPU model caching"},
        ]
    )

    st.subheader("2. Option A — Streamlit Community Cloud (Recommended · 100% Free)")
    st.markdown(
        """
        1. Push your repository to GitHub (`main` branch).
        2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
        3. Click **New app**, select `SURYA00714/deepfake-voice-detection-voxguard`, branch `main`, and set Main file path to `app/streamlit_app.py`.
        4. Click **Deploy** — Streamlit Cloud automatically installs `packages.txt` (`ffmpeg`, `libsndfile1`) and `requirements.txt`.
        """
    )

    st.subheader("3. Option B — Hugging Face Spaces (Free 2 vCPU · 16 GB RAM)")
    st.markdown(
        """
        1. Create a new Space on [huggingface.co/spaces](https://huggingface.co/spaces) and choose **Docker** or **Streamlit** SDK.
        2. Push the repo or connect GitHub Actions to sync `main`.
        3. Set `app_file: app/streamlit_app.py` in `README.md` frontmatter if using the Streamlit SDK.
        """
    )

    st.subheader("4. Option C — Render / Railway Container (Free Web Service)")
    st.code(
        """# Start command for Render / Railway / Docker
streamlit run app/streamlit_app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true""",
        language="bash",
    )

    st.subheader("5. Performance & Cold-Start Best Practices")
    st.markdown(
        """
        - **Single Model Load**: `@st.cache_resource` loads `models/best_model.pt` once per container lifecycle.
        - **CPU Thread Cap**: `torch.set_num_threads(min(4, os.cpu_count() or 1))` prevents thread contention on shared serverless vCPUs.
        - **Zero Disk Bloat**: `temporary_audio_file()` unlinks uploaded bytes immediately after decoding; session SQLite lives in `/tmp`.
        """
    )
