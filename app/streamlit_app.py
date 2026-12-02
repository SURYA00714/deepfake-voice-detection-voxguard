"""
VoxGuard AI — Deepfake Voice Detection Web Application.

Multi-page audio-forensics platform built on Ruthwik2/deepfake-audio-detection
(SpecNetCNN + 16 kHz Log-Mel), featuring an interactive Three.js 3D landing page,
initial forensic boot loader, sliding-window CPU inference, magic-byte upload
validation, and session-scoped SQLite analysis history.

Run locally:
    streamlit run app/streamlit_app.py
"""
from __future__ import annotations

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
    render_aura_template,
    render_loading_screen,
)
from app.history import (  # noqa: E402
    add_entry,
    clear_entries,
    delete_entry,
    get_session_db_path,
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
    page_title="VoxGuard AI · Deepfake Voice Detection",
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
        col_brand, _, col_cta = st.columns([2.2, 4.3, 1.5])
        with col_brand:
            st.markdown(
                """
                <div class="nav-brand">
                    <div class="nav-mark">V</div>
                    <div>
                        <div class="nav-name">VoxGuard</div>
                        <div class="nav-sub">Hear Beyond Reality</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col_cta:
            if st.button("Launch Studio →", key="top_launch_studio", type="primary", use_container_width=True):
                _navigate("Detection Studio")
        st.markdown("<div style='border-bottom:1px solid #273247; margin:0.55rem 0 1.4rem 0;'></div>", unsafe_allow_html=True)
        return

    col_brand, col_nav = st.columns([2.2, 5.8])
    with col_brand:
        st.markdown(
            """
            <div class="nav-brand">
                <div class="nav-mark">V</div>
                <div>
                    <div class="nav-name">VoxGuard</div>
                    <div class="nav-sub">Hear Beyond Reality</div>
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

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)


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

    fig, ax = plt.subplots(figsize=(6.5, 2.8), facecolor="#080B12")
    ax.set_facecolor("#101522")
    ax.plot(times, y_plot, color="#42D9FF", linewidth=0.75)
    ax.set_title("Audio Waveform", color="#F1F5F9", fontsize=10, fontweight="bold", pad=8)
    ax.set_xlabel("Time (s)", color="#94A3B8", fontsize=8.5)
    ax.set_ylabel("Amplitude", color="#94A3B8", fontsize=8.5)
    ax.tick_params(colors="#94A3B8", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#273247")
    ax.grid(alpha=0.2, color="#384663")
    fig.tight_layout()
    return fig


def _plot_logmel(feat: np.ndarray, sr: int, hop: int):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6.5, 2.8), facecolor="#080B12")
    ax.set_facecolor("#101522")
    im = ax.imshow(
        feat,
        origin="lower",
        aspect="auto",
        cmap="magma",
        extent=[0, feat.shape[1] * hop / sr, 0, feat.shape[0]],
    )
    ax.set_title("Log-Mel Spectrogram (Model Input)", color="#F1F5F9", fontsize=10, fontweight="bold", pad=8)
    ax.set_xlabel("Time (s)", color="#94A3B8", fontsize=8.5)
    ax.set_ylabel("Mel Bin", color="#94A3B8", fontsize=8.5)
    ax.tick_params(colors="#94A3B8", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#273247")
    cbar = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.03)
    cbar.ax.tick_params(colors="#94A3B8", labelsize=7.5)
    cbar.set_label("Norm. dB", color="#94A3B8", fontsize=8)
    fig.tight_layout()
    return fig


def _plot_segment_timeline(probs: list, times: list):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    mids = [(s + e) * 0.5 for s, e in times]
    pcts = [p * 100.0 for p in probs]

    fig, ax = plt.subplots(figsize=(10.0, 2.4), facecolor="#080B12")
    ax.set_facecolor("#101522")
    ax.plot(mids, pcts, color="#42D9FF", marker="o", markersize=4, linewidth=1.6)
    ax.axhline(50.0, color="#F87171", linestyle="--", linewidth=1.1, alpha=0.9, label="50% Threshold")
    ax.fill_between(mids, pcts, 0, color="#42D9FF", alpha=0.10)
    ax.set_ylim(0, 105)
    ax.set_title("Segment-by-Segment Deepfake Probability (4.0s Sliding Windows)", color="#F1F5F9", fontsize=10, fontweight="bold", pad=8)
    ax.set_xlabel("Window Center Time (s)", color="#94A3B8", fontsize=8.5)
    ax.set_ylabel("Fake Prob. (%)", color="#94A3B8", fontsize=8.5)
    ax.tick_params(colors="#94A3B8", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#273247")
    ax.grid(alpha=0.2, color="#384663")
    ax.legend(loc="upper right", frameon=False, labelcolor="#F87171", fontsize=8)
    fig.tight_layout()
    return fig


def _render_home_page() -> None:
    render_aura_template("landing.html", height=2400)
    st.markdown("<div style='height:0.75rem'></div>", unsafe_allow_html=True)
    _, cta_col, _ = st.columns([1.5, 2.0, 1.5])
    if cta_col.button("Open Detection Studio →", key="landing_bottom_cta", type="primary", use_container_width=True):
        _navigate("Detection Studio")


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


def _render_detection_page(bundle, db_path: Path) -> None:
    st.header("Audio Detection Studio")
    st.caption(
        "Upload a speech recording to listen, inspect its acoustic features, and run genuine SpecNetCNN classification."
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
    analyze_clicked = btn_col.button("Analyze Audio →", type="primary", use_container_width=True)
    if analyze_clicked:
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
        "Metadata is stored in a session-scoped SQLite database. "
        "Uploaded audio recordings are never retained."
    )

    entries = list_entries(db_path)
    if not entries:
        st.info("No analyses recorded in this session yet. Go to Detection Studio to analyze an audio clip.")
        if st.button("Go to Detection Studio →", type="primary"):
            _navigate("Detection Studio")
        return

    real_count = sum(1 for e in entries if e["prediction"] == "REAL")
    fake_count = len(entries) - real_count

    s1, s2, s3 = st.columns(3)
    s1.metric("Total Analyses", len(entries))
    s2.metric("REAL Predictions", real_count)
    s3.metric("FAKE Predictions", fake_count)

    import csv
    import io

    csv_buf = io.StringIO()
    writer = csv.DictWriter(
        csv_buf,
        fieldnames=["id", "created_at", "filename", "duration_sec", "prediction", "confidence", "real_probability", "fake_probability", "inference_ms"],
    )
    writer.writeheader()
    for row in entries:
        writer.writerow({k: row.get(k) for k in writer.fieldnames})

    act1, act2 = st.columns([1, 1])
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
            if st.button("Delete", key=f"del_{row['id']}"):
                delete_entry(db_path, row["id"])
                st.rerun()


def _render_architecture_page() -> None:
    render_aura_template("technology.html", height=1450)
    metrics = load_eval_metrics()
    if metrics:
        st.subheader("Recorded Test Metrics (Fake-or-Real Dataset)")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Test Accuracy", f"{metrics['accuracy']*100:.2f}%")
        m2.metric("Equal Error Rate (EER)", f"{metrics['eer']*100:.2f}%")
        m3.metric("Macro F1", f"{metrics['f1_macro']*100:.2f}%")
        m4.metric("Test Samples", f"{metrics['n_samples']:,}")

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


def _render_security_page() -> None:
    render_aura_template("about.html", height=1300)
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


def main() -> None:
    inject_global_styles()
    db_path = _init_session()

    # Initial session preloader (shown once on first boot, then cached)
    if not st.session_state["booted"]:
        boot_slot = st.empty()
        with boot_slot.container():
            render_loading_screen()
        try:
            get_model_bundle(DEFAULT_MODEL)
        except Exception:
            pass
        time.sleep(0.9)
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
