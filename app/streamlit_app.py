"""
VoxGuard AI — Deepfake Voice Detection Platform.

Conicorn-inspired Light Editorial multi-page web application backed by
Ruthwik2/deepfake-audio-detection (SpecNetCNN + 16 kHz Log-Mel), sliding-window
CPU inference, magic-byte + silence validation, and session-scoped SQLite history.

Run locally:
    streamlit run app/streamlit_app.py
"""
from __future__ import annotations

import csv
import io
import json
import os
import sys
import time
import uuid
from pathlib import Path
from typing import Dict, Optional

import numpy as np
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.audio_utils import (  # noqa: E402
    ALLOWED_EXTENSIONS,
    MAX_DURATION_SEC,
    MAX_FILE_SIZE_BYTES,
    AudioValidationError,
    inspect_audio_file,
    temporary_audio_file,
    validate_upload_bytes,
)
from app.components import (  # noqa: E402
    inject_global_styles,
    render_conicorn_3d_stage,
    render_loading_screen,
)
from app.history import (  # noqa: E402
    add_entry,
    clear_entries,
    delete_entry,
    get_session_db_path,
    get_summary_stats,
    list_entries,
)
from src.predict import load_bundle, predict_waveform_segments  # noqa: E402

DEFAULT_MODEL = str(ROOT / "models" / "best_model.pt")
METRICS_PATH = ROOT / "reports" / "metrics.json"
FIGURES_DIR = ROOT / "reports" / "figures"
ACCEPTED_EXTS = sorted(ext.lstrip(".") for ext in ALLOWED_EXTENSIONS)

PAGES = ["Home", "Detection Studio", "Analysis History", "Architecture", "Security"]
PAGE_SLUGS = {
    "home": "Home",
    "studio": "Detection Studio",
    "history": "Analysis History",
    "architecture": "Architecture",
    "security": "Security",
}
SLUG_BY_PAGE = {v: k for k, v in PAGE_SLUGS.items()}

DISCLAIMER_TEXT = (
    "The result is an AI-generated prediction and should not be treated as definitive "
    "forensic proof. Detection performance may vary with audio quality, compression, "
    "language, recording conditions, and unseen voice-generation techniques."
)

st.set_page_config(
    page_title="VoxGuard · Deepfake Voice Detection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)


@st.cache_resource(show_spinner=False)
def get_model_bundle(model_path: str):
    """Load SpecNetCNN once on CPU and reuse across requests."""
    import torch

    torch.set_num_threads(min(4, os.cpu_count() or 1))
    return load_bundle(model_path, device=torch.device("cpu"))


@st.cache_data(show_spinner=False)
def load_eval_metrics() -> Optional[Dict]:
    if not METRICS_PATH.exists():
        return None
    try:
        return json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return None


def _init_session() -> Path:
    if "session_id" not in st.session_state:
        st.session_state["session_id"] = uuid.uuid4().hex
    if "last_analysis" not in st.session_state:
        st.session_state["last_analysis"] = None
    qp_page = st.query_params.get("page")
    if isinstance(qp_page, list):
        qp_page = qp_page[0] if qp_page else None
    if qp_page and qp_page.lower() in PAGE_SLUGS:
        st.session_state["page"] = PAGE_SLUGS[qp_page.lower()]
    elif "page" not in st.session_state:
        st.session_state["page"] = "Home"
    if "booted" not in st.session_state:
        st.session_state["booted"] = False
    return get_session_db_path(st.session_state["session_id"])


def _navigate(page: str) -> None:
    st.session_state["page"] = page
    st.query_params["page"] = SLUG_BY_PAGE.get(page, "home")
    st.rerun()


def _render_navbar() -> None:
    current = st.session_state.get("page", "Home")
    if current == "Home":
        col_brand, col_mid, col_cta = st.columns([2.2, 4.2, 1.6])
        with col_brand:
            st.markdown(
                """
                <div class="nav-brand">
                    <div class="nav-mark">V</div>
                    <div>
                        <div class="nav-name">VoxGuard</div>
                        <div class="nav-sub">Acoustic Forensics</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col_mid:
            m1, m2, m3, m4 = st.columns(4)
            if m1.button("Studio", key="home_nav_studio", type="secondary", use_container_width=True):
                _navigate("Detection Studio")
            if m2.button("History", key="home_nav_history", type="secondary", use_container_width=True):
                _navigate("Analysis History")
            if m3.button("Model", key="home_nav_arch", type="secondary", use_container_width=True):
                _navigate("Architecture")
            if m4.button("Security", key="home_nav_sec", type="secondary", use_container_width=True):
                _navigate("Security")
        with col_cta:
            if st.button("Get Started →", key="top_launch_studio", type="primary", use_container_width=True):
                _navigate("Detection Studio")
        st.markdown("<div style='height:0.25rem'></div>", unsafe_allow_html=True)
        return

    col_brand, col_nav = st.columns([2.2, 5.8])
    with col_brand:
        st.markdown(
            """
            <div class="nav-brand">
                <div class="nav-mark">V</div>
                <div>
                    <div class="nav-name">VoxGuard</div>
                    <div class="nav-sub">Acoustic Forensics</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    nav_labels = {
        "Home": "Home",
        "Detection Studio": "Studio",
        "Analysis History": "History",
        "Architecture": "Model",
        "Security": "Security",
    }
    with col_nav:
        nav_cols = st.columns(len(PAGES))
        for idx, page_name in enumerate(PAGES):
            btn_type = "primary" if current == page_name else "secondary"
            if nav_cols[idx].button(
                nav_labels.get(page_name, page_name),
                key=f"nav_{page_name}",
                type=btn_type,
                use_container_width=True,
            ):
                _navigate(page_name)

    st.markdown("<div style='border-bottom:1px solid rgba(17,19,24,0.08); margin:0.55rem 0 1.4rem 0;'></div>", unsafe_allow_html=True)


def _plot_waveform(y: np.ndarray, sr: int):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    max_points = 8000
    if y.size > max_points:
        step = max(1, y.size // max_points)
        y_plot = y[::step]
        times = np.linspace(0.0, y.size / sr, num=y_plot.size)
    else:
        y_plot = y
        times = np.arange(y.size) / sr

    fig, ax = plt.subplots(figsize=(6.5, 2.8), facecolor="#FFFFFF")
    ax.set_facecolor("#F8F9FB")
    ax.plot(times, y_plot, color="#111318", linewidth=0.75)
    ax.set_title("Audio Waveform", color="#111318", fontsize=10, fontweight="bold", pad=8)
    ax.set_xlabel("Time (s)", color="#525866", fontsize=8.5)
    ax.set_ylabel("Amplitude", color="#525866", fontsize=8.5)
    ax.tick_params(colors="#525866", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#E2E5EC")
    ax.grid(alpha=0.35, color="#CBD5E1")
    fig.tight_layout()
    return fig


def _plot_logmel(feat: np.ndarray, sr: int, hop: int):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6.5, 2.8), facecolor="#FFFFFF")
    ax.set_facecolor("#F8F9FB")
    im = ax.imshow(
        feat,
        origin="lower",
        aspect="auto",
        cmap="inferno",
        extent=[0, feat.shape[1] * hop / sr, 0, feat.shape[0]],
    )
    ax.set_title("Log-Mel Spectrogram (Model Input)", color="#111318", fontsize=10, fontweight="bold", pad=8)
    ax.set_xlabel("Time (s)", color="#525866", fontsize=8.5)
    ax.set_ylabel("Mel Bin", color="#525866", fontsize=8.5)
    ax.tick_params(colors="#525866", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#E2E5EC")
    cbar = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.03)
    cbar.ax.tick_params(colors="#525866", labelsize=7.5)
    cbar.set_label("Norm. dB", color="#525866", fontsize=8)
    fig.tight_layout()
    return fig


def _plot_segment_timeline(probs: list, times: list):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    mids = [(s + e) * 0.5 for s, e in times]
    pcts = [p * 100.0 for p in probs]

    fig, ax = plt.subplots(figsize=(10.0, 2.4), facecolor="#FFFFFF")
    ax.set_facecolor("#F8F9FB")
    ax.plot(mids, pcts, color="#111318", marker="o", markersize=4, linewidth=1.6)
    ax.axhline(50.0, color="#D97706", linestyle="--", linewidth=1.1, alpha=0.9, label="50% Threshold")
    ax.fill_between(mids, pcts, 0, color="#111318", alpha=0.07)
    ax.set_ylim(0, 105)
    ax.set_title("Segment-by-Segment Deepfake Probability (4.0s Sliding Windows)", color="#111318", fontsize=10, fontweight="bold", pad=8)
    ax.set_xlabel("Window Center Time (s)", color="#525866", fontsize=8.5)
    ax.set_ylabel("Fake Prob. (%)", color="#525866", fontsize=8.5)
    ax.tick_params(colors="#525866", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#E2E5EC")
    ax.grid(alpha=0.35, color="#CBD5E1")
    ax.legend(loc="upper right", frameon=False, labelcolor="#D97706", fontsize=8)
    fig.tight_layout()
    return fig


def _render_home_page() -> None:
    metrics = load_eval_metrics()
    acc_str = f"{metrics['accuracy']*100:.2f}%" if metrics else "92.27%"
    eer_str = f"{metrics['eer']*100:.2f}%" if metrics else "5.53%"
    samples_str = f"{metrics['n_samples']:,}" if metrics else "4,634"

    render_conicorn_3d_stage(acc_str=acc_str, eer_str=eer_str)

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    _, c1, c2, _ = st.columns([1.6, 1.5, 1.4, 1.6])
    with c1:
        if st.button("Open Detection Studio →", key="hero_get_started", type="primary", use_container_width=True):
            _navigate("Detection Studio")
    with c2:
        if st.button("Model Architecture", key="hero_arch", type="secondary", use_container_width=True):
            _navigate("Architecture")

    st.markdown(
        f"""
        <div class="statement-wrap">
            <div class="statement-pill">● WHO WE SERVE</div>
            <div class="statement-text">
                We help journalists, investigators, and teams
                <span class="statement-muted">verify speech authenticity across real-world recordings with zero audio retention.</span>
            </div>
        </div>

        <div class="grid-3">
            <div class="ed-card">
                <div class="stat-num">{acc_str}<span>ACCURACY</span></div>
                <div class="ed-body" style="margin-top:0.3rem;">Evaluated on Fake-or-Real benchmark speech clips</div>
            </div>
            <div class="ed-card">
                <div class="stat-num">{eer_str}<span>EER</span></div>
                <div class="ed-body" style="margin-top:0.3rem;">Equal Error Rate across balanced genuine &amp; spoof audio</div>
            </div>
            <div class="ed-card">
                <div class="stat-num">{samples_str}<span>CLIPS</span></div>
                <div class="ed-body" style="margin-top:0.3rem;">Tested with 16 kHz 128-bin Log-Mel Spectrograms</div>
            </div>
        </div>

        <div class="section-header">
            <div class="section-kicker">01 · Workflow</div>
            <h2 class="section-title">Three-Stage Forensic Pipeline</h2>
        </div>
        <div class="grid-3">
            <div class="ed-card">
                <div>
                    <div class="ed-kicker">01 · Ingestion</div>
                    <div class="ed-title">Magic-Byte Validation</div>
                    <div class="ed-body">Verifies container headers (WAV, FLAC, MP3, OGG, M4A, AAC), rejects silent or corrupt streams, and deletes temp files immediately.</div>
                </div>
            </div>
            <div class="ed-card">
                <div>
                    <div class="ed-kicker">02 · Spectroscopy</div>
                    <div class="ed-title">Log-Mel Feature Map</div>
                    <div class="ed-body">Resamples to 16 kHz mono and extracts instance-normalized 128-bin Log-Mel spectrograms across overlapping 4.0s sliding windows.</div>
                </div>
            </div>
            <div class="ed-card">
                <div>
                    <div class="ed-kicker">03 · Inference</div>
                    <div class="ed-title">SpecNetCNN Scoring</div>
                    <div class="ed-body">4-block 2D CNN evaluates every window in a single CPU batch, surfacing peak synthetic timestamps and REAL vs. FAKE probabilities.</div>
                </div>
            </div>
        </div>

        <div class="section-header">
            <div class="section-kicker">02 · Applications</div>
            <h2 class="section-title">Built For High-Trust Verification</h2>
        </div>
        <div class="grid-4">
            <div class="ed-card">
                <div>
                    <div class="ed-title">Journalists</div>
                    <div class="ed-body">Verify leaked audio clips and interview recordings before publication.</div>
                </div>
            </div>
            <div class="ed-card">
                <div>
                    <div class="ed-title">Investigators</div>
                    <div class="ed-body">Inspect segment-level synthetic spikes across longer voice evidence.</div>
                </div>
            </div>
            <div class="ed-card">
                <div>
                    <div class="ed-title">Financial &amp; Support</div>
                    <div class="ed-body">Screen suspicious voice-call recordings for potential cloning fraud.</div>
                </div>
            </div>
            <div class="ed-card">
                <div>
                    <div class="ed-title">Individuals</div>
                    <div class="ed-body">Check unexpected voice notes from messaging apps in seconds.</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height:1.4rem'></div>", unsafe_allow_html=True)
    st.subheader("Frequently Asked Questions")
    with st.expander("How does VoxGuard detect AI-generated speech?"):
        st.markdown(
            "Every recording is resampled to 16 kHz mono, sliced into overlapping 4.0-second windows, "
            "converted into 128-bin instance-normalized Log-Mel spectrograms, and scored by a trained "
            "4-block PyTorch `SpecNetCNN` classifier."
        )
    with st.expander("Why does VoxGuard analyze multiple 4-second segments?"):
        st.markdown(
            "Longer recordings often contain pauses or natural-sounding intros where synthetic artefacts "
            "are subtle. Sliding-window inference evaluates the full timeline and aggregates the strongest "
            "windows so localized TTS or vocoder signatures are not missed."
        )
    with st.expander("Are my uploaded audio files stored on the server?"):
        st.markdown(
            "No. Uploaded audio is validated in memory, written to a private temporary file only for "
            "decoding, and deleted immediately after inference completes."
        )


def _render_results(analysis: Dict) -> None:
    import matplotlib.pyplot as plt

    res = analysis["result"]
    meta = analysis["meta"]
    is_real = res["label"] == 0
    verdict_class = "REAL" if is_real else "FAKE"
    verdict_sub = (
        "Genuine Human Speech Detected" if is_real else "AI-Generated / Synthetic Voice Detected"
    )
    card_cls = "verdict-real" if is_real else "verdict-fake"
    badge = "✅" if is_real else "⚠️"
    conf_pct = res["confidence"] * 100.0
    p_real_pct = res["p_genuine"] * 100.0
    p_fake_pct = res["p_deepfake"] * 100.0

    st.markdown(
        f"""
        <div class="verdict-card {card_cls}">
            <div class="verdict-label">{badge} Prediction: {verdict_class} ({conf_pct:.1f}% Confidence)</div>
            <div class="verdict-sub">{verdict_sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Classification", verdict_class)
    c2.metric("Confidence", f"{conf_pct:.1f}%")
    c3.metric("Real Probability", f"{p_real_pct:.1f}%")
    c4.metric("Fake Probability", f"{p_fake_pct:.1f}%")

    st.progress(
        min(max(res["p_deepfake"], 0.0), 1.0),
        text=f"Deepfake Probability: {p_fake_pct:.1f}%  |  Real Probability: {p_real_pct:.1f}%",
    )

    peak_start, peak_end = res["peak_window"]
    st.markdown(
        f"""
        <div class="meta-box">
            <strong>File:</strong> {meta['filename']} &nbsp;|&nbsp;
            <strong>Duration:</strong> {meta['duration_sec']:.2f}s &nbsp;|&nbsp;
            <strong>Segments:</strong> {res['segment_count']} &times; 4.0s &nbsp;|&nbsp;
            <strong>Peak Fake Window:</strong> {res['peak_prob']*100:.1f}% ({peak_start:.1f}s–{peak_end:.1f}s) &nbsp;|&nbsp;
            <strong>Inference:</strong> {analysis['inference_ms']:.0f} ms
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div class="disclaimer-box"><strong>Disclaimer:</strong> {DISCLAIMER_TEXT}</div>',
        unsafe_allow_html=True,
    )

    st.subheader("Audio Forensics Visualizations")
    v1, v2 = st.columns(2)
    with v1:
        fig_w = _plot_waveform(analysis["waveform"], analysis["waveform_sr"])
        st.pyplot(fig_w, use_container_width=True)
        plt.close(fig_w)
    with v2:
        fig_m = _plot_logmel(analysis["feat"], analysis["model_sr"], analysis["hop_length"])
        st.pyplot(fig_m, use_container_width=True)
        plt.close(fig_m)

    if res["segment_count"] > 1:
        fig_t = _plot_segment_timeline(res["segment_probs"], res["segment_times"])
        st.pyplot(fig_t, use_container_width=True)
        plt.close(fig_t)

        with st.expander(f"Inspect All {res['segment_count']} Sliding-Window Segment Scores"):
            seg_rows = [
                {
                    "Window": f"{s:.1f}s – {e:.1f}s",
                    "Fake Prob (%)": f"{p * 100.0:.1f}%",
                    "Real Prob (%)": f"{(1.0 - p) * 100.0:.1f}%",
                    "Window Flag": "FAKE" if p >= 0.5 else "REAL",
                }
                for (s, e), p in zip(res["segment_times"], res["segment_probs"])
            ]
            st.table(seg_rows)


def _render_detection_page(bundle, db_path: Path) -> None:
    st.header("Audio Detection Studio")
    st.caption(
        "Upload a speech recording or record live audio to inspect acoustic features and run SpecNetCNN classification."
    )
    st.markdown(
        """
        <div class="grid-4" style="margin-bottom:1.1rem;">
            <div class="ed-card">
                <div class="ed-kicker">Formats</div>
                <div class="ed-body">WAV · FLAC · MP3 · OGG · M4A · AAC</div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">Limits</div>
                <div class="ed-body">Max 15 MB · 0.1s – 120s duration</div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">Inference</div>
                <div class="ed-body">16 kHz · 4.0s sliding windows (CPU)</div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">Privacy</div>
                <div class="ed-body">Magic-byte check · Zero audio retention</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    max_mb = MAX_FILE_SIZE_BYTES // (1024 * 1024)
    input_tab_upload, input_tab_mic = st.tabs(["📁 Upload Audio File", "🎙️ Record Microphone (Mobile / Desktop)"])
    with input_tab_upload:
        uploaded = st.file_uploader(
            f"Upload Audio Recording (Max {max_mb} MB · Max {int(MAX_DURATION_SEC)}s · {', '.join(e.upper() for e in ACCEPTED_EXTS)})",
            type=ACCEPTED_EXTS,
            help="Uploaded audio is processed in a private temporary file and deleted immediately after analysis.",
        )
    with input_tab_mic:
        mic_audio = st.audio_input("Record a voice sample directly from your device microphone")

    active_file = uploaded or mic_audio
    if active_file is None:
        st.info("Select an audio file or record a voice sample above to begin analysis.")
        with st.expander("What each verdict means"):
            st.markdown(
                "- **REAL (Genuine Human)**: Acoustic and harmonic patterns across the 4.0s windows align with natural human speech.\n"
                "- **FAKE (AI-Generated)**: Sliding windows detected vocoder/TTS spectro-temporal artefacts above the 50% threshold.\n"
                "- **Confidence Percentage**: Model probability of the predicted class; always inspect the segment timeline for localized spikes."
            )
        recent = list_entries(db_path)[:5]
        if recent:
            st.subheader("Recent Session Analyses")
            for row in recent:
                st.caption(
                    f"`{row['created_at']}` · **{row['filename']}** · "
                    f"**{row['prediction']}** ({row['confidence']*100:.1f}% confidence, "
                    f"{row['duration_sec']:.2f}s)"
                )
        return

    raw_bytes = bytes(active_file.getbuffer())
    raw_name = getattr(active_file, "name", None) or "mic_recording.wav"
    try:
        clean_name, ext = validate_upload_bytes(raw_bytes, raw_name)
    except AudioValidationError as exc:
        st.error(f"Invalid upload: {exc}")
        return

    size_kb = len(raw_bytes) / 1024.0
    st.audio(raw_bytes, format=f"audio/{ext.lstrip('.')}")

    st.caption(
        f"Selected: **{clean_name}** · Size: **{size_kb:.1f} KB** · "
        f"Format: **{ext.lstrip('.').upper()}**"
    )

    _, btn_col, _ = st.columns([1.5, 2.0, 1.5])
    if btn_col.button("Analyze Audio →", type="primary", use_container_width=True):
        with st.spinner("Validating audio and running SpecNetCNN sliding-window inference…"):
            try:
                with temporary_audio_file(raw_bytes, ext) as tmp_path:
                    meta, waveform, waveform_sr = inspect_audio_file(
                        tmp_path, clean_name, len(raw_bytes)
                    )
                    import librosa

                    model_sr = bundle.audio_cfg.sample_rate
                    model_wave = (
                        librosa.resample(waveform, orig_sr=waveform_sr, target_sr=model_sr)
                        if waveform_sr != model_sr
                        else waveform
                    )
                    t0 = time.perf_counter()
                    result = predict_waveform_segments(bundle, model_wave)
                    feat = result.pop("representative_feat")
                    inference_ms = (time.perf_counter() - t0) * 1000.0
            except AudioValidationError as exc:
                st.error(f"Audio validation failed: {exc}")
                return
            except Exception as exc:  # noqa: BLE001
                st.error(f"Analysis failed: {exc}")
                return

        pred_label = "REAL" if result["label"] == 0 else "FAKE"
        add_entry(
            db_path,
            filename=meta.filename,
            file_size_kb=size_kb,
            duration_sec=meta.duration_sec,
            prediction=pred_label,
            confidence=result["confidence"],
            real_probability=result["p_genuine"],
            fake_probability=result["p_deepfake"],
            inference_ms=inference_ms,
        )

        st.session_state["last_analysis"] = {
            "upload_sig": (clean_name, len(raw_bytes)),
            "result": result,
            "meta": {
                "filename": meta.filename,
                "duration_sec": meta.duration_sec,
                "sample_rate": meta.sample_rate,
            },
            "waveform": waveform,
            "waveform_sr": waveform_sr,
            "feat": feat,
            "model_sr": bundle.audio_cfg.sample_rate,
            "hop_length": bundle.feat_cfg.hop_length,
            "inference_ms": inference_ms,
        }

    last = st.session_state.get("last_analysis")
    if last and last.get("upload_sig") == (clean_name, len(raw_bytes)):
        _render_results(last)


def _render_history_page(db_path: Path) -> None:
    st.header("Session Analysis History")
    st.caption(
        "Metadata is stored in a session-scoped SQLite database. Uploaded audio recordings are never retained."
    )

    entries = list_entries(db_path)
    if not entries:
        st.info("No analyses recorded in this session yet. Go to Detection Studio to analyze an audio clip.")
        if st.button("Go to Detection Studio →", type="primary"):
            _navigate("Detection Studio")
        return

    stats = get_summary_stats(db_path)
    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Total Analyses", stats["total"])
    s2.metric("REAL Predictions", stats["real_count"])
    s3.metric("FAKE Predictions", stats["fake_count"])
    s4.metric("Avg. Confidence", f"{stats['avg_confidence']*100:.1f}%")

    csv_buf = io.StringIO()
    fieldnames = [
        "id", "created_at", "filename", "duration_sec", "prediction",
        "confidence", "real_probability", "fake_probability", "inference_ms",
    ]
    writer = csv.DictWriter(csv_buf, fieldnames=fieldnames)
    writer.writeheader()
    for row in entries:
        writer.writerow({k: row.get(k) for k in fieldnames})

    act1, act2, _ = st.columns([1.4, 1.4, 2.2])
    with act1:
        st.download_button(
            "Export CSV Report",
            data=csv_buf.getvalue(),
            file_name="voxguard_analysis_history.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with act2:
        if st.button("Clear All History", type="secondary", use_container_width=True):
            clear_entries(db_path)
            st.rerun()

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    for row in entries:
        col_info, col_del = st.columns([6, 1])
        with col_info:
            badge = "✅ REAL" if row["prediction"] == "REAL" else "⚠️ FAKE"
            st.markdown(
                f"**{badge}** · `{row['filename']}` · "
                f"Confidence: **{row['confidence']*100:.1f}%** "
                f"(Real: {row['real_probability']*100:.1f}% / Fake: {row['fake_probability']*100:.1f}%) · "
                f"{row['duration_sec']:.2f}s · {row['created_at']}"
            )
        with col_del:
            if st.button("Delete", key=f"del_{row['id']}", use_container_width=True):
                delete_entry(db_path, row["id"])
                st.rerun()


def _render_architecture_page() -> None:
    st.header("Architecture & Backend Pipeline")
    st.markdown(
        """
        **VoxGuard AI** ([`SURYA00714/deepfake-voice-detection-voxguard`](https://github.com/SURYA00714/deepfake-voice-detection-voxguard))
        runs a self-contained PyTorch **SpecNetCNN** audio-forensics backend (`models/best_model.pt`)
        with deterministic training-time signal processing and batched CPU inference.
        """
    )

    st.markdown(
        """
        <div class="grid-4" style="margin:1rem 0 1.5rem 0;">
            <div class="ed-card">
                <div class="ed-kicker">app/audio_utils.py</div>
                <div class="ed-title">Ingestion Guard</div>
                <div class="ed-body">Sanitizes filenames, checks container magic bytes, enforces size/duration/silence rules, and unlinks temp files.</div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">src/features.py</div>
                <div class="ed-title">DSP Extractor</div>
                <div class="ed-body">Resamples to 16 kHz mono and computes 128-bin Log-Mel spectrograms with per-clip Z-score normalization.</div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">src/predict.py</div>
                <div class="ed-title">Sliding Inference</div>
                <div class="ed-body">Slices audio into 4.0s windows (2.0s hop), runs batched <code>torch.inference_mode()</code>, and aggregates Top-K scores.</div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">app/history.py</div>
                <div class="ed-title">Session SQLite</div>
                <div class="ed-body">Stores non-sensitive prediction metadata per browser session with CSV export and delete controls.</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    metrics = load_eval_metrics()
    if metrics:
        st.subheader("Recorded Test Metrics (Fake-or-Real Dataset)")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Test Accuracy", f"{metrics['accuracy']*100:.2f}%")
        m2.metric("Equal Error Rate (EER)", f"{metrics['eer']*100:.2f}%")
        m3.metric("Genuine Accuracy", f"{metrics['per_class_accuracy']['Genuine']*100:.2f}%")
        m4.metric("Deepfake Accuracy", f"{metrics['per_class_accuracy']['Deepfake']*100:.2f}%")

    st.subheader("DSP & Feature Extraction Parameters")
    st.table(
        [
            {"Parameter": "Sample Rate", "Value": "16,000 Hz (mono)", "Purpose": "Uniform Nyquist range (0–8 kHz) across codecs"},
            {"Parameter": "Window / Hop", "Value": "4.0s window · 2.0s hop", "Purpose": "Captures localized TTS artefacts in long recordings"},
            {"Parameter": "STFT Config", "Value": "n_fft=1024 · hop_length=256 · win=1024", "Purpose": "High spectro-temporal resolution (251 frames/4s)"},
            {"Parameter": "Mel Filterbank", "Value": "128 bins · 20 Hz – 8,000 Hz · top_db=80", "Purpose": "Exposes vocoder harmonic smoothing & phase cues"},
            {"Parameter": "Normalization", "Value": "Per-clip Instance Z-score", "Purpose": "Eliminates microphone gain & loudness bias"},
        ]
    )

    st.subheader("SpecNetCNN Layer Specification")
    st.table(
        [
            {"Stage": "ConvBlock 1", "Configuration": "Conv2d(1→32, 3×3) ×2 · BN · ReLU · MaxPool(2)", "Output Shape": "(B, 32, 64, 125)"},
            {"Stage": "ConvBlock 2", "Configuration": "Conv2d(32→64, 3×3) ×2 · BN · ReLU · MaxPool(2)", "Output Shape": "(B, 64, 32, 62)"},
            {"Stage": "ConvBlock 3", "Configuration": "Conv2d(64→128, 3×3) ×2 · BN · ReLU · MaxPool(2)", "Output Shape": "(B, 128, 16, 31)"},
            {"Stage": "ConvBlock 4", "Configuration": "Conv2d(128→128, 3×3) ×2 · BN · ReLU · MaxPool(2)", "Output Shape": "(B, 128, 8, 15)"},
            {"Stage": "Global Pool & Head", "Configuration": "AdaptiveAvgPool2d(1) → Linear(128→64) → Linear(64→2)", "Output Shape": "(B, 2) Logits"},
        ]
    )

    fig_files = [
        ("Confusion Matrix", FIGURES_DIR / "confusion_matrix.png"),
        ("ROC Curve", FIGURES_DIR / "roc_curve.png"),
        ("Training History", FIGURES_DIR / "training_history.png"),
    ]
    existing_figs = [(title, p) for title, p in fig_files if p.exists()]
    if existing_figs:
        st.subheader("Model Evaluation Figures")
        cols = st.columns(len(existing_figs))
        for idx, (title, fig_path) in enumerate(existing_figs):
            cols[idx].image(str(fig_path), caption=title, use_container_width=True)

    st.subheader("Repository")
    st.markdown(
        "- **Source Repository**: [`SURYA00714/deepfake-voice-detection-voxguard`](https://github.com/SURYA00714/deepfake-voice-detection-voxguard)"
    )


def _render_security_page() -> None:
    st.header("Security, Privacy & Ephemeral Lifecycle")
    st.markdown(
        """
        <div class="grid-4" style="margin:0.75rem 0 1.4rem 0;">
            <div class="ed-card">
                <div class="ed-kicker">Step 01</div>
                <div class="ed-title">Magic-Byte Check</div>
                <div class="ed-body">Verifies binary container headers before decoding; never trusts file extensions alone.</div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">Step 02</div>
                <div class="ed-title">Silence &amp; Bounds</div>
                <div class="ed-body">Enforces 15 MB max size, 0.1s–120s duration, NaN/Inf, and non-silence checks.</div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">Step 03</div>
                <div class="ed-title">Isolated CPU Run</div>
                <div class="ed-body">Decodes inside a private temp file and runs SpecNetCNN on CPU with zero external APIs.</div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">Step 04</div>
                <div class="ed-title">Immediate Unlink</div>
                <div class="ed-body">Deletes the temp file in a <code>finally</code> block; history is isolated per session in SQLite.</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Validated Container Signatures")
    st.table(
        [
            {"Format": "WAV", "Magic Header": "RIFF....WAVE", "Max Size": "15 MB", "Duration": "0.1s – 120s"},
            {"Format": "FLAC", "Magic Header": "fLaC", "Max Size": "15 MB", "Duration": "0.1s – 120s"},
            {"Format": "MP3", "Magic Header": "ID3 / 0xFF 0xE0+", "Max Size": "15 MB", "Duration": "0.1s – 120s"},
            {"Format": "OGG", "Magic Header": "OggS", "Max Size": "15 MB", "Duration": "0.1s – 120s"},
            {"Format": "M4A", "Magic Header": "....ftyp", "Max Size": "15 MB", "Duration": "0.1s – 120s"},
            {"Format": "AAC", "Magic Header": "0xFFF ADTS / ftyp", "Max Size": "15 MB", "Duration": "0.1s – 120s"},
        ]
    )

    st.markdown(
        f'<div class="disclaimer-box"><strong>Forensic Disclaimer:</strong> {DISCLAIMER_TEXT}</div>',
        unsafe_allow_html=True,
    )


def main() -> None:
    inject_global_styles()
    db_path = _init_session()

    if not st.session_state["booted"]:
        boot_slot = st.empty()
        with boot_slot.container():
            render_loading_screen()
        try:
            get_model_bundle(DEFAULT_MODEL)
        except Exception:
            pass
        time.sleep(0.85)
        st.session_state["booted"] = True
        boot_slot.empty()

    _render_navbar()

    try:
        bundle = get_model_bundle(DEFAULT_MODEL)
    except FileNotFoundError:
        st.error(
            f"Model checkpoint not found at `{DEFAULT_MODEL}`. "
            "Ensure `models/best_model.pt` is present in the repository."
        )
        st.stop()
    except Exception as exc:  # noqa: BLE001
        st.error(f"Failed to load detection model: {exc}")
        st.stop()

    page = st.session_state.get("page", "Home")
    if page == "Home":
        _render_home_page()
    elif page == "Detection Studio":
        _render_detection_page(bundle, db_path)
    elif page == "Analysis History":
        _render_history_page(db_path)
    elif page == "Architecture":
        _render_architecture_page()
    elif page == "Security":
        _render_security_page()
    else:
        _render_home_page()


if __name__ == "__main__":
    main()
