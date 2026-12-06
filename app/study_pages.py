"""
Dedicated Study Guide & Serverless Free Cloud Deployment Guide pages for VoxGuard.
"""
from __future__ import annotations

import io
import textwrap
from typing import List, Tuple

import streamlit as st


def build_study_guide_pdf_bytes() -> bytes:
    """Generate a multi-page A4 Study Guide PDF using Matplotlib PdfPages (zero extra deps)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages

    buf = io.BytesIO()

    def _new_page(page_num: int, total_pages: int, section: str):
        fig = plt.figure(figsize=(8.27, 11.69), dpi=150)
        fig.patch.set_facecolor("#FFFFFF")
        ax = fig.add_axes([0, 0, 1, 1])
        ax.axis("off")
        ax.text(0.07, 0.955, "VOXGUARD AI · ACOUSTIC FORENSICS STUDY GUIDE", fontsize=8, fontweight="bold", color="#525866", family="monospace")
        ax.text(0.93, 0.955, section.upper(), fontsize=8, fontweight="bold", color="#525866", ha="right", family="monospace")
        ax.plot([0.07, 0.93], [0.945, 0.945], color="#E2E5EC", lw=0.8)
        ax.plot([0.07, 0.93], [0.055, 0.055], color="#E2E5EC", lw=0.8)
        ax.text(0.07, 0.038, "Repository: SURYA00714/deepfake-voice-detection-voxguard", fontsize=7.5, color="#8B92A2", family="monospace")
        ax.text(0.93, 0.038, f"Page {page_num} of {total_pages}", fontsize=7.5, color="#8B92A2", ha="right", family="monospace")
        return fig, ax

    def _draw_blocks(ax, y_start: float, blocks: List[Tuple[str, str, int]], wrap_w: int = 86) -> float:
        y = y_start
        for kind, text, extra_gap in blocks:
            if kind == "h1":
                ax.text(0.07, y, text, fontsize=18, fontweight="bold", color="#111318", va="top")
                y -= 0.038 + extra_gap * 0.004
            elif kind == "h2":
                ax.text(0.07, y, text, fontsize=12.5, fontweight="bold", color="#111318", va="top")
                y -= 0.028 + extra_gap * 0.003
            elif kind == "kv":
                key, val = text.split("::", 1)
                wrapped = textwrap.wrap(val.strip(), width=wrap_w - 18)
                ax.text(0.07, y, f"• {key.strip()}:", fontsize=9.2, fontweight="bold", color="#111318", va="top")
                ax.text(0.27, y, wrapped[0] if wrapped else "", fontsize=9.2, color="#333842", va="top")
                y -= 0.019
                for cont in wrapped[1:]:
                    ax.text(0.27, y, cont, fontsize=9.2, color="#333842", va="top")
                    y -= 0.018
                y -= extra_gap * 0.004
            else:
                for line in textwrap.wrap(text, width=wrap_w):
                    ax.text(0.07, y, line, fontsize=9.5, color="#333842", va="top")
                    y -= 0.019
                y -= extra_gap * 0.005
        return y

    total = 7
    with PdfPages(buf) as pdf:
        # Page 1: Cover & Executive Overview
        fig, ax = _new_page(1, total, "Overview")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "VoxGuard AI: Deepfake Voice Detection", 2),
                ("h2", "Comprehensive Technical Study Guide & Architecture Reference", 3),
                ("p", "VoxGuard AI is a privacy-first acoustic forensics platform built with PyTorch and Streamlit. It distinguishes genuine human speech from AI-synthesized voice clones (Text-to-Speech and Voice Conversion) using 128-bin Log-Mel spectrograms and a 4-block 2D Convolutional Neural Network (SpecNetCNN).", 3),
                ("h2", "Verified Benchmark Summary (Fake-or-Real Held-Out Test Set)", 2),
                ("kv", "Evaluated Clips::4,634 balanced speech recordings (2,264 Genuine / 2,370 Deepfake)", 1),
                ("kv", "Test Accuracy::92.27% overall classification accuracy", 1),
                ("kv", "Equal Error Rate::5.53% EER at operating threshold 0.2093 (FAR 5.53% / FRR 5.52%)", 1),
                ("kv", "Macro F1 Score::0.9226 (Genuine F1: 0.9256 · Deepfake F1: 0.9197)", 1),
                ("kv", "Per-Class Accuracy::Genuine 98.32% · Deepfake 86.50%", 2),
                ("h2", "Core Platform Capabilities (11 Dedicated Pages)", 2),
                ("p", "1. Home Overview  2. Detection Studio (Upload & Mic)  3. Acoustic Lab (16 kHz Synthesizer & Band Energy)  4. Compare Clips (A/B)  5. Analysis History (SQLite + CSV)  6. Model Architecture (Live CPU Tensor Benchmark)  7. Benchmarks  8. Security (Magic-Byte Sandbox)  9. Field Guide  10. Study Guide  11. Free Cloud Deploy.", 1),
            ],
        )
        pdf.savefig(fig)
        plt.close(fig)

        # Page 2: Objectives & Existing vs Proposed
        fig, ax = _new_page(2, total, "Objectives & Comparison")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "1. Project Objectives", 2),
                ("kv", "Forensic Accuracy::Detect subtle neural vocoder artifacts (high-frequency roll-off, harmonic over-smoothing, phase continuity) via 128-bin Log-Mel spectroscopy.", 2),
                ("kv", "Zero Retention::Validate and decode uploads inside isolated temporary files deleted immediately in a finally block; never persist raw audio.", 2),
                ("kv", "CPU Portability::Run deterministic PyTorch inference on standard CPUs with zero paid GPU APIs, enabling free serverless cloud hosting.", 3),
                ("h1", "2. Existing System vs. Proposed VoxGuard System", 2),
                ("kv", "Features::Existing: Raw 1D waveforms or MFCCs lose high-frequency vocoder cues. Proposed: 128-bin Log-Mel (20-8,000 Hz) with per-clip Z-score.", 2),
                ("kv", "Long Clips::Existing: Truncates audio to 2-4s, missing spliced deepfakes. Proposed: 4.0s sliding windows (2.0s hop) + Top-K aggregation.", 2),
                ("kv", "Security::Existing: Trusts file extensions (.wav/.mp3). Proposed: Binary magic-byte header verification + 15 MB / 0.1s-120s / silence checks.", 2),
                ("kv", "Deployment::Existing: Needs GPU servers or external APIs with privacy risks. Proposed: Compact SpecNetCNN (< 2 MB) running locally on CPU.", 1),
            ],
        )
        pdf.savefig(fig)
        plt.close(fig)

        # Page 3: Word-by-Word Glossary
        fig, ax = _new_page(3, total, "Glossary")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "3. Word-by-Word Technical Glossary", 2),
                ("kv", "Deepfake Voice::Synthetic speech generated by Text-to-Speech (TTS) or Voice Conversion (VC) models.", 1),
                ("kv", "Sample Rate (16 kHz)::16,000 samples/sec; provides an 8 kHz Nyquist ceiling covering human speech formants.", 1),
                ("kv", "STFT::Short-Time Fourier Transform (n_fft=1024, hop=256) mapping waveform time slices into frequency bins.", 1),
                ("kv", "Mel Filterbank::128 perceptually spaced frequency bands emphasizing speech harmonics and exposing vocoder cutoffs.", 1),
                ("kv", "Log-Mel Spectrogram::Log-compressed Mel power matrix (128 x 251) fed as a 2D tensor into SpecNetCNN.", 1),
                ("kv", "Z-Score Norm::(X - mean) / (std + 1e-6) per window; removes microphone gain and recording loudness bias.", 1),
                ("kv", "Sliding Window::Overlapping 4.0s chunks (2.0s hop) so spliced synthetic segments are caught anywhere in a clip.", 1),
                ("kv", "Conv2d & BN::2D convolutional kernels (3x3) + BatchNorm2d extracting spectral edges and harmonic smoothness.", 1),
                ("kv", "AdaptiveAvgPool2d::Pools spatial feature maps to 1x1 before Linear(128->64->2), keeping parameter count compact.", 1),
                ("kv", "Softmax::Normalizes 2-class logits into calibrated P(Genuine) and P(Deepfake) probabilities summing to 1.0.", 1),
                ("kv", "EER (5.53%)::Equal Error Rate where False Acceptance Rate (FAR) equals False Rejection Rate (FRR).", 1),
                ("kv", "Magic-Byte Check::Inspects raw binary file headers (RIFF, fLaC, ID3, OggS, ftyp) rather than trusting file extensions.", 1),
            ],
        )
        pdf.savefig(fig)
        plt.close(fig)

        # Page 4: Working & SpecNetCNN Architecture
        fig, ax = _new_page(4, total, "Architecture")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "4. End-to-End Working & SpecNetCNN Architecture", 2),
                ("kv", "Stage 1 Ingestion::app/audio_utils.py sanitizes filenames, checks <= 15 MB & magic bytes, decodes mono waveform, checks 0.1s-120s & non-silence, and unlinks temp file.", 2),
                ("kv", "Stage 2 DSP::src/features.py resamples to 16,000 Hz mono, pads/slices 4.0s (64,000 samples) windows at 2.0s hop, computes 128-bin Log-Mel (top_db=80.0), and Z-scores.", 2),
                ("kv", "Stage 3 Inference::src/model.py & src/predict.py evaluate all windows in one CPU batch under torch.inference_mode() and aggregate Top-K (k <= 3) fake probabilities.", 2),
                ("kv", "Stage 4 Audit::app/history.py writes non-sensitive metadata (filename, verdict, probabilities, duration, timestamp) to session-scoped SQLite with CSV export.", 3),
                ("h2", "SpecNetCNN Layer Topology (Input Shape: B x 1 x 128 x 251)", 2),
                ("kv", "ConvBlock 1::Conv2d(1->32, 3x3) x2 + BN + ReLU + MaxPool(2) + Dropout2d(0.3) -> (B, 32, 64, 125)", 1),
                ("kv", "ConvBlock 2::Conv2d(32->64, 3x3) x2 + BN + ReLU + MaxPool(2) + Dropout2d(0.3) -> (B, 64, 32, 62)", 1),
                ("kv", "ConvBlock 3::Conv2d(64->128, 3x3) x2 + BN + ReLU + MaxPool(2) + Dropout2d(0.3) -> (B, 128, 16, 31)", 1),
                ("kv", "ConvBlock 4::Conv2d(128->128, 3x3) x2 + BN + ReLU + MaxPool(2) + Dropout2d(0.3) -> (B, 128, 8, 15)", 1),
                ("kv", "Classifier Head::AdaptiveAvgPool2d(1) -> Linear(128->64) -> ReLU -> Dropout(0.3) -> Linear(64->2) Logits", 1),
            ],
        )
        pdf.savefig(fig)
        plt.close(fig)

        # Page 5: Hardware & Software Requirements
        fig, ax = _new_page(5, total, "Requirements")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "5. Hardware & Software Requirements", 2),
                ("h2", "Hardware Requirements", 1),
                ("kv", "Processor (CPU)::Minimum: 2-core x86_64/ARM64 CPU · Recommended: 4+ core CPU with AVX2/NEON", 1),
                ("kv", "Memory (RAM)::Minimum: 1.5 GB RAM · Recommended: 4 GB+ RAM for multi-clip comparison", 1),
                ("kv", "Disk Storage::Minimum: 500 MB free · Recommended: 2 GB+ for datasets and evaluation figures", 1),
                ("kv", "Audio Input::Browser file upload or optional microphone for live capture in Detection Studio", 3),
                ("h2", "Software Requirements", 1),
                ("kv", "Operating System::Linux (Ubuntu/Debian), macOS, or Windows 10/11", 1),
                ("kv", "Python Runtime::Python 3.10 - 3.13", 1),
                ("kv", "Deep Learning::PyTorch (CPU build) + NumPy", 1),
                ("kv", "Audio Codecs::librosa, soundfile, ffmpeg, libsndfile1 (installed via packages.txt on Linux cloud)", 1),
                ("kv", "Web & Storage::Streamlit 1.40+, Matplotlib, SQLite3 (stdlib), pytest", 1),
            ],
        )
        pdf.savefig(fig)
        plt.close(fig)

        # Page 6: Input & Output Designs
        fig, ax = _new_page(6, total, "Input & Output Design")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "6. Input & Output Design Specifications", 2),
                ("h2", "Input Design & Validation Rules", 1),
                ("kv", "WAV::Magic header RIFF....WAVE · Max 15 MB · 0.1s-120s duration", 1),
                ("kv", "FLAC::Magic header fLaC · Max 15 MB · 0.1s-120s duration", 1),
                ("kv", "MP3::Magic header ID3 or 0xFF 0xE0+ sync · Max 15 MB · 0.1s-120s duration", 1),
                ("kv", "OGG / M4A / AAC::Magic headers OggS / ....ftyp / 0xFFF ADTS · Max 15 MB · 0.1s-120s duration", 1),
                ("kv", "Tensor Input::Float32 batch (N_windows, 1, 128, 251) after 16 kHz mono resampling & Z-score", 3),
                ("h2", "Output Design (UI, Reports & Audit Storage)", 1),
                ("kv", "Verdict Display::REAL or FAKE pill, calibrated confidence %, P(FAKE), P(REAL), and peak timestamp", 1),
                ("kv", "Visual Plots::Time-domain Waveform, 128-bin Log-Mel Spectrogram, and Sliding-Window Timeline", 1),
                ("kv", "Audit Storage::Session-scoped SQLite table storing id, filename, verdict, probabilities, duration, created_at", 1),
                ("kv", "Exports::Downloadable CSV audit log (History), per-clip JSON report (Studio), and Study Guide PDF", 1),
            ],
        )
        pdf.savefig(fig)
        plt.close(fig)

        # Page 7: Benchmarks & Serverless Cloud Deployment
        fig, ax = _new_page(7, total, "Benchmarks & Cloud Deploy")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "7. Evaluation Benchmarks & Free Cloud Deployment", 2),
                ("h2", "Held-Out Confusion Matrix (4,634 Clips)", 1),
                ("kv", "Genuine Clips::2,226 True Genuine · 38 False Deepfake (98.32% Genuine accuracy)", 1),
                ("kv", "Deepfake Clips::320 False Genuine · 2,050 True Deepfake (86.50% Deepfake accuracy)", 3),
                ("h2", "Serverless Free Cloud Deployment Platforms", 1),
                ("kv", "Streamlit Cloud::100% free tier. Connect SURYA00714/deepfake-voice-detection-voxguard (main), entrypoint app/streamlit_app.py. Auto-installs packages.txt & requirements.txt.", 2),
                ("kv", "HF Spaces::Free 2 vCPU / 16 GB RAM. Choose Streamlit SDK and set app_file: app/streamlit_app.py.", 2),
                ("kv", "Render / Railway::Use: streamlit run app/streamlit_app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true", 2),
                ("kv", "CLI Inference::python src/predict.py --audio clip.wav --model models/best_model.pt", 1),
            ],
        )
        pdf.savefig(fig)
        plt.close(fig)

    buf.seek(0)
    return buf.getvalue()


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

    st.download_button(
        "Download Detailed Study Guide (PDF) →",
        data=build_study_guide_pdf_bytes(),
        file_name="VoxGuard_Study_Guide.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True,
        key="download_study_pdf",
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
