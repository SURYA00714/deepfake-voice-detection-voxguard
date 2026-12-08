"""
Dedicated Study Guide, 10-Page Full Project Report PDF Generator,
and Free Serverless Cloud Deployment Guide (with Custom Domain & GitHub Auto-Deploy).
"""
from __future__ import annotations

import io
import textwrap
from typing import List, Tuple

import streamlit as st


@st.cache_data(show_spinner=False)
def build_study_guide_pdf_bytes() -> bytes:
    """Generate a comprehensive 10-page A4 Project Report & Study Guide PDF."""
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
        ax.text(0.07, 0.955, "VOXGUARD AI · COMPLETE PROJECT REPORT & STUDY GUIDE", fontsize=8, fontweight="bold", color="#525866", family="monospace")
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
                ax.text(0.07, y, text, fontsize=17.5, fontweight="bold", color="#111318", va="top")
                y -= 0.036 + extra_gap * 0.004
            elif kind == "h2":
                ax.text(0.07, y, text, fontsize=12, fontweight="bold", color="#111318", va="top")
                y -= 0.026 + extra_gap * 0.003
            elif kind == "kv":
                key, val = text.split("::", 1)
                wrapped = textwrap.wrap(val.strip(), width=wrap_w - 19)
                ax.text(0.07, y, f"• {key.strip()}:", fontsize=9.1, fontweight="bold", color="#111318", va="top")
                ax.text(0.28, y, wrapped[0] if wrapped else "", fontsize=9.1, color="#333842", va="top")
                y -= 0.0185
                for cont in wrapped[1:]:
                    ax.text(0.28, y, cont, fontsize=9.1, color="#333842", va="top")
                    y -= 0.018
                y -= extra_gap * 0.0035
            else:
                for line in textwrap.wrap(text, width=wrap_w):
                    ax.text(0.07, y, line, fontsize=9.3, color="#333842", va="top")
                    y -= 0.0185
                y -= extra_gap * 0.0045
        return y

    total = 10
    with PdfPages(buf) as pdf:
        # Page 1: Cover & Executive Overview
        fig, ax = _new_page(1, total, "Overview")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "VoxGuard AI: Deepfake Voice Detection", 2),
                ("h2", "Full Technical Project Report, User Journeys & Study Guide", 3),
                ("p", "VoxGuard AI is a privacy-first acoustic forensics platform built with PyTorch and Streamlit. It distinguishes genuine human speech from AI-synthesized voice clones (Text-to-Speech and Voice Conversion) using 128-bin Log-Mel spectrograms and a 4-block 2D Convolutional Neural Network (SpecNetCNN).", 3),
                ("h2", "Verified Benchmark Summary (Fake-or-Real Held-Out Test Set)", 2),
                ("kv", "Evaluated Clips::4,634 balanced speech recordings (2,264 Genuine / 2,370 Deepfake)", 1),
                ("kv", "Test Accuracy::92.27% overall classification accuracy", 1),
                ("kv", "Equal Error Rate::5.53% EER at operating threshold 0.2093 (FAR 5.53% / FRR 5.52%)", 1),
                ("kv", "Macro F1 Score::0.9226 (Genuine F1: 0.9256 · Deepfake F1: 0.9197)", 1),
                ("kv", "Per-Class Accuracy::Genuine 98.32% · Deepfake 86.50%", 2),
                ("h2", "11-Page Multi-Page Platform Architecture", 2),
                ("p", "1. Home Overview  2. Detection Studio (Upload & Mic)  3. Acoustic Lab (16 kHz Synthesizer & Band Energy)  4. Compare Clips (A/B)  5. Analysis History (SQLite + CSV)  6. Model Architecture (Live CPU Tensor Benchmark)  7. Benchmarks  8. Security (Magic-Byte Sandbox)  9. Field Guide  10. Study Guide  11. Free Cloud Deploy.", 2),
                ("h2", "Design & Theme System", 1),
                ("p", "Dual-theme UI supporting Conicorn Light Studio (#F2F3F6 / #FFFFFF) and True AMOLED Black (#000000 / #0A0A0D) with synchronized Matplotlib charts, zero-iframe 3D WebGL stage, and 3-line left-aligned menu navigation.", 1),
            ],
        )
        pdf.savefig(fig)
        plt.close(fig)

        # Page 2: Problem Statement, Objectives & Existing vs Proposed
        fig, ax = _new_page(2, total, "Objectives & Comparison")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "1. Problem Statement & Objectives", 2),
                ("p", "Modern neural TTS and zero-shot voice conversion models can clone a human voice from seconds of audio, creating fraud, impersonation, and misinformation risks. Existing detectors often depend on cloud GPU APIs that retain user audio or rely on naive 1D features that miss localized synthetic splices.", 2),
                ("kv", "Objective 1 (Forensic)::Achieve high spoof detection accuracy (>92%) by capturing harmonic smoothing and high-frequency vocoder roll-off via 128-bin Log-Mel spectrograms.", 1),
                ("kv", "Objective 2 (Privacy)::Enforce zero audio retention: validate binary magic headers, decode inside isolated temp files, and unlink immediately in a finally block.", 1),
                ("kv", "Objective 3 (Portability)::Execute SpecNetCNN deterministically on standard CPUs with zero external API dependencies, enabling $0 serverless cloud hosting.", 2),
                ("h1", "2. Existing System vs. Proposed VoxGuard System", 2),
                ("kv", "Feature Map::Existing: Raw 1D waveforms or low-order MFCCs lose upper-band vocoder cues. Proposed: 128-bin Log-Mel (20-8,000 Hz) with per-clip Z-score normalization.", 2),
                ("kv", "Long Audio::Existing: Truncates clips to fixed 2-4s, missing spliced deepfake segments. Proposed: 4.0s sliding windows (2.0s hop) with batched CPU inference & Top-K aggregation.", 2),
                ("kv", "File Security::Existing: Trusts file extensions (.wav/.mp3), vulnerable to disguised payloads. Proposed: Binary magic-byte header verification + 15 MB / 0.1s-120s / silence bounds.", 2),
                ("kv", "Hosting Cost::Existing: Requires paid GPU VMs or third-party APIs. Proposed: Compact SpecNetCNN (< 2 MB checkpoint) running locally on free CPU serverless tiers.", 1),
            ],
        )
        pdf.savefig(fig)
        plt.close(fig)

        # Page 3: Word-by-Word Technical Glossary
        fig, ax = _new_page(3, total, "Glossary")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "3. Word-by-Word Technical Glossary", 2),
                ("kv", "Deepfake Voice::Synthetic speech generated by Text-to-Speech (TTS) or Voice Conversion (VC) neural networks.", 1),
                ("kv", "Sample Rate (16 kHz)::16,000 amplitude samples per second; yields an 8 kHz Nyquist ceiling covering speech formants.", 1),
                ("kv", "STFT::Short-Time Fourier Transform (n_fft=1024, hop=256) converting time-domain audio into spectral frames.", 1),
                ("kv", "Mel Filterbank::128 perceptually spaced frequency bands emphasizing speech harmonics and exposing vocoder cutoffs.", 1),
                ("kv", "Log-Mel Spectrogram::Log-compressed Mel power matrix (128 x 251) used as the 2D input tensor to SpecNetCNN.", 1),
                ("kv", "Z-Score Norm::(X - mean) / (std + 1e-6) per window; removes microphone gain and recording loudness bias.", 1),
                ("kv", "Sliding Window::Overlapping 4.0s chunks (2.0s hop) so spliced synthetic segments are detected anywhere in a clip.", 1),
                ("kv", "Conv2d & BN::2D convolutional filters (3x3) + BatchNorm2d extracting spectral edges and harmonic smoothness.", 1),
                ("kv", "AdaptiveAvgPool2d::Pools feature maps to 1x1 before Linear(128->64->2), keeping parameter count compact.", 1),
                ("kv", "Softmax::Converts raw 2-class logits into calibrated P(Genuine) and P(Deepfake) probabilities summing to 1.0.", 1),
                ("kv", "EER (5.53%)::Equal Error Rate where False Acceptance Rate (FAR) equals False Rejection Rate (FRR).", 1),
                ("kv", "Magic-Byte Check::Inspects raw binary file headers (RIFF, fLaC, ID3, OggS, ftyp) rather than trusting extensions.", 1),
                ("kv", "SQLite Audit::Session-scoped local database storing non-sensitive verdict metadata with CSV export.", 1),
            ],
        )
        pdf.savefig(fig)
        plt.close(fig)

        # Page 4: End-to-End Working & SpecNetCNN Architecture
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

        # Page 5: Complete User & System Journeys
        fig, ax = _new_page(5, total, "User & System Journeys")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "5. Complete User & System Journeys", 2),
                ("h2", "Journey 1: Forensic Investigator Scan (/ -> /studio -> /history)", 1),
                ("p", "1) User lands on Home (/) featuring the 3D acoustic stage and toggles Light Studio / AMOLED Black.  2) Clicks 'Start Forensic Scan' or opens top-left Menu -> Detection Studio (/studio).  3) Uploads WAV/FLAC/MP3/OGG/M4A/AAC or records microphone.  4) Ingestion Guard validates magic bytes, size, duration & non-silence, then unlinks temp file.  5) SpecNetCNN scores all 4.0s windows and renders REAL/FAKE verdict, waveform, Log-Mel spectrogram, timeline, JSON download & saves to SQLite (/history).", 2),
                ("h2", "Journey 2: Acoustic Lab Signal Exploration (/lab)", 1),
                ("p", "1) User selects Uploaded Audio or Built-in 16 kHz Signal Synthesizer (Harmonic Formant Sweep, High-Cut Vocoder Sim, Pure 440 Hz).  2) Inspects Low (0-1 kHz), Mid (1-4 kHz), High (4-8 kHz) energy shares, Spectral Centroid, ZCR & RMS.  3) Clicks 'Score This Signal with SpecNetCNN' for immediate live inference.", 2),
                ("h2", "Journey 3: A/B Clip Comparison & Security Sandbox (/compare, /security)", 1),
                ("p", "1) On /compare, user uploads Reference Clip A and Suspect Clip B to view side-by-side verdicts, Log-Mel plots, and Synthetic Probability Delta |A - B|.  2) On /security, user tests real or spoofed headers (e.g. HTML disguised as .wav) to verify Ingestion Guard rejection.", 2),
                ("h2", "Journey 4: Architecture Introspection & Benchmarks (/model, /benchmarks)", 1),
                ("p", "User inspects live ModelBundle parameter counts, simulates clip durations (1s-60s) to compute exact window batch shapes, runs a live CPU PyTorch forward-pass benchmark, and reviews held-out ROC/confusion metrics.", 1),
            ],
        )
        pdf.savefig(fig)
        plt.close(fig)

        # Page 6: Hardware & Software Requirements
        fig, ax = _new_page(6, total, "Requirements")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "6. Hardware & Software Requirements", 2),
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

        # Page 7: Input & Output Designs
        fig, ax = _new_page(7, total, "Input & Output Design")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "7. Input & Output Design Specifications", 2),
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

        # Page 8: Security & Privacy Architecture
        fig, ax = _new_page(8, total, "Security & Privacy")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "8. Security, Threat Model & Privacy Architecture", 2),
                ("kv", "Extension Spoofing::Blocked by binary magic-byte inspection before librosa/soundfile ever touches the stream.", 2),
                ("kv", "Path Traversal::sanitize_filename() strips directory components and unsafe characters via Path(name).name.", 2),
                ("kv", "Resource Exhaustion::Hard 15 MB upload cap and 0.1s-120s decoded duration limit prevent memory/CPU DoS.", 2),
                ("kv", "Silent/Corrupt Audio::Rejects NaN/Inf waveforms and silent clips below RMS energy floor.", 2),
                ("kv", "Zero Audio Retention::tempfile.mkstemp() writes to a private file deleted unconditionally in finally.", 2),
                ("kv", "Zero Iframe Leaks::3D WebGL stage uses st.html(..., unsafe_allow_javascript=True) directly in DOM, eliminating sandboxed iframe console warnings.", 1),
            ],
        )
        pdf.savefig(fig)
        plt.close(fig)

        # Page 9: Testing, Verification & Performance
        fig, ax = _new_page(9, total, "Testing & Performance")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "9. Testing, Verification & Performance Engineering", 2),
                ("kv", "Unit & Integration::pytest suite (12 tests) covering audio_utils validation, spoofed header rejection, SpecNetCNN checkpoint inference, SQLite CRUD, and dual-theme CSS.", 2),
                ("kv", "Runtime AppTest::Streamlit AppTest + live headless server verification across all 22 route combinations (11 pages x 2 themes) with zero tracebacks.", 2),
                ("kv", "CLS Optimization::Removed initial blocking boot overlay and time.sleep(), eliminating 0.27 post-paint layout shift.", 2),
                ("kv", "Mobile UX (360px)::Single-line topbar with left-aligned 3-line Menu, hidden sub-labels on narrow screens, and horizontally scrollable data tables.", 2),
                ("kv", "CPU Thread Tuning::torch.set_num_threads(min(4, os.cpu_count() or 1)) + @st.cache_resource single model load.", 1),
            ],
        )
        pdf.savefig(fig)
        plt.close(fig)

        # Page 10: Best Free Serverless Cloud Deployment with Custom Domain & Auto-Deploy
        fig, ax = _new_page(10, total, "Cloud Deployment")
        _draw_blocks(
            ax,
            0.90,
            [
                ("h1", "10. Best Free Serverless Deployment (Custom Domain + Auto-Deploy)", 2),
                ("h2", "Recommended: Render Free Web Service (Free Custom Domain + Auto-Deploy)", 1),
                ("kv", "Why Best::100% Free tier, auto-deploys on every git push to GitHub main, and includes native Free Custom Domain + Free automatic Let's Encrypt HTTPS/SSL.", 2),
                ("kv", "Build Command::pip install -r requirements.txt (for Docker with ffmpeg/libsndfile1, use standard Python + apt-get).", 1),
                ("kv", "Start Command::streamlit run app/streamlit_app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true", 1),
                ("kv", "Custom Domain::In Render Dashboard -> Settings -> Custom Domains -> Add your domain (e.g. voxguard.yourdomain.com) and point a CNAME record to your-app.onrender.com.", 2),
                ("h2", "Alternative: Streamlit Community Cloud (Zero-Config, No Sleep)", 1),
                ("kv", "Pros & Tradeoff::100% Free, auto-deploys on GitHub commit, stays warm longer, includes packages.txt (ffmpeg). Gives a free custom *.streamlit.app subdomain (not full root CNAME).", 2),
                ("h2", "Alternative: Hugging Face Spaces (Free 2 vCPU / 16 GB RAM)", 1),
                ("kv", "Setup::Select Streamlit SDK, connect GitHub Actions or repo push, set app_file: app/streamlit_app.py.", 1),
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
            <p class="section-sub">Detailed 10-page project report covering word-by-word glossary, objectives, existing vs. proposed system, user journeys, hardware/software requirements, input/output designs, and cloud deployment.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.download_button(
        "Download Full 10-Page Project Report & Study Guide (PDF) →",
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

    st.subheader("4. Complete User & System Journeys")
    st.markdown(
        """
        - **Journey 1 — Forensic Scan (`/ → /studio → /history`)**: Open Home, toggle Light Studio / AMOLED Black, launch Detection Studio, upload or record audio, pass Magic-Byte Ingestion Guard, run batched `SpecNetCNN` inference, inspect waveform/Log-Mel/timeline, export JSON, and audit in SQLite History.
        - **Journey 2 — Acoustic Lab (`/lab`)**: Upload audio or synthesize deterministic 16 kHz calibration waveforms (`Harmonic Formant Sweep`, `High-Cut Vocoder Sim`, `Pure 440 Hz`), inspect Low/Mid/High band energy shares, and score directly with `SpecNetCNN`.
        - **Journey 3 — A/B Comparison & Security Sandbox (`/compare`, `/security`)**: Compare two recordings side-by-side (`|P(FAKE)_A − P(FAKE)_B|`) and test spoofed `.wav` headers against `AudioValidationError`.
        - **Journey 4 — Model Introspection & Benchmarks (`/model`, `/benchmarks`)**: Inspect live `ModelBundle` parameter counts, run live CPU tensor forward-pass benchmarks, and review held-out ROC/confusion metrics.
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
            {"Direction": "Output (Export)", "Artifact / Schema": "JSON / CSV / SQLite", "Details": "Session-scoped SQLite rows + downloadable CSV audit log, JSON report & 10-page Study Guide PDF"},
        ]
    )


def render_deploy_guide_page() -> None:
    st.markdown(
        """
        <div class="section-header" style="margin-top:0.2rem;">
            <div class="section-kicker">Cloud Operations · Free Serverless Deployment</div>
            <h2 class="section-title">Free Cloud Deployment with Custom Domain &amp; GitHub Auto-Deploy</h2>
            <p class="section-sub">Best free options supporting automatic deployment on every GitHub push and custom domain HTTPS.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("1. Best & Recommended: Render Free Tier (Custom Domain + Auto-Deploy + Free SSL)")
    st.markdown(
        """
        **Why Render is #1 when you want a custom domain (`voxguard.yourdomain.com`) + $0/mo + auto-deploy on GitHub commit:**
        1. Connect `SURYA00714/deepfake-voice-detection-voxguard` (`main` branch) in [render.com](https://render.com) → **New Web Service** (**Free** plan).
        2. **Auto-Deploy**: Enabled automatically — every `git push origin main` triggers a fresh build & deploy.
        3. **Build Command**: `pip install -r requirements.txt`
        4. **Start Command**: `streamlit run app/streamlit_app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`
        5. **Free Custom Domain + SSL**: In Render **Settings → Custom Domains**, add your domain and create a `CNAME` DNS record pointing to `<your-service>.onrender.com` (Render provisions Let's Encrypt HTTPS automatically).
        """
    )

    st.subheader("2. Fastest Zero-Config Streamlit Host: Streamlit Community Cloud ($0/mo)")
    st.markdown(
        """
        - Auto-deploys on every `git push` to `main` and reads `packages.txt` (`ffmpeg`, `libsndfile1`) + `requirements.txt` automatically.
        - Gives a free customizable `*.streamlit.app` subdomain (e.g., `voxguard-ai.streamlit.app`).
        """
    )

    st.subheader("3. Alternative: Hugging Face Spaces (Free 2 vCPU · 16 GB RAM)")
    st.markdown(
        """
        - Choose **Streamlit** SDK on [huggingface.co/spaces](https://huggingface.co/spaces), sync from GitHub `main`, and set `app_file: app/streamlit_app.py`.
        """
    )
