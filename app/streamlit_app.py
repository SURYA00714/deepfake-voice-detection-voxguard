"""
VoxGuard AI — Single-Page Progressive Deepfake Voice Detection Platform.

Features:
- Switchable Top-Right Theme Toggle: Conicorn Light Studio <-> True AMOLED Black (#000000)
- Single-Page Progressive Unlock Flow (Stage 01 Hero -> Stage 02 Studio ->
  Stage 03 Results -> Stage 04 History -> Stage 05 Technical Architecture & Security)
  plus direct top-bar navigation & URL query-param deep links (?page=...&theme=...)
- Real PyTorch SpecNetCNN sliding-window inference (models/best_model.pt)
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
)
from app.history import (  # noqa: E402
    add_entry,
    clear_entries,
    delete_entry,
    get_session_db_path,
    get_summary_stats,
    list_entries,
)
from app.pages_extra import (  # noqa: E402
    render_benchmarks_page,
    render_compare_page,
    render_guide_page,
    render_lab_page,
)
from app.study_pages import (  # noqa: E402
    render_deploy_guide_page,
    render_study_guide_page,
)
from src.predict import load_bundle, predict_waveform_segments  # noqa: E402

DEFAULT_MODEL = str(ROOT / "models" / "best_model.pt")
METRICS_PATH = ROOT / "reports" / "metrics.json"
FIGURES_DIR = ROOT / "reports" / "figures"
ACCEPTED_EXTS = sorted(ext.lstrip(".") for ext in ALLOWED_EXTENSIONS)

FORENSICS_SUITE = [("studio", "Detection Studio"), ("lab", "Acoustic Lab"), ("compare", "Compare Clips")]
MODEL_SUITE = [("model", "Architecture"), ("benchmarks", "Benchmarks")]
OPS_SUITE = [
    ("history", "Analysis History"),
    ("security", "Security"),
    ("guide", "Field Guide"),
    ("study", "Study Guide"),
    ("deploy", "Cloud Deploy"),
]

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

    qp_theme = st.query_params.get("theme")
    if isinstance(qp_theme, list):
        qp_theme = qp_theme[0] if qp_theme else None
    if qp_theme in ("light", "amoled"):
        st.session_state["theme"] = qp_theme
    elif "theme" not in st.session_state:
        st.session_state["theme"] = "light"

    return get_session_db_path(st.session_state["session_id"])


def _toggle_theme() -> None:
    new_theme = "amoled" if st.session_state.get("theme", "light") == "light" else "light"
    st.session_state["theme"] = new_theme
    st.query_params["theme"] = new_theme
    st.rerun()


def _render_navbar(pages_map: Dict[str, st.Page], nav_groups: list[tuple[str, list[tuple[str, str]]]]) -> None:
    theme_mode = st.session_state.get("theme", "light")
    theme_label = "☀️ Studio" if theme_mode == "amoled" else "🌙 AMOLED"

    with st.container(key="vg_topbar", horizontal=True, wrap=False, horizontal_alignment="distribute"):
        with st.container(key="vg_left_group", horizontal=True, wrap=False, gap="small"):
            with st.popover("☰ Menu", type="secondary"):
                for group_title, items in nav_groups:
                    st.caption(group_title)
                    for slug, label in items:
                        st.page_link(
                            pages_map[slug],
                            label=label,
                            query_params={"theme": theme_mode},
                            use_container_width=True,
                        )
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
        with st.container(key="vg_top_actions", horizontal=True, wrap=False, gap="small"):
            if st.button(theme_label, key="theme_toggle_btn", type="secondary"):
                _toggle_theme()


def _render_submenu(pages_map: Dict[str, st.Page], suite_items: list[tuple[str, str]], theme_mode: str) -> None:
    with st.container(key="vg_submenu", horizontal=True, wrap=False, gap="small"):
        for slug, label in suite_items:
            st.page_link(
                pages_map[slug],
                label=label,
                query_params={"theme": theme_mode},
            )


def _chart_palette(theme_mode: str) -> Dict[str, str]:
    if theme_mode == "amoled":
        return {
            "fig_bg": "#000000",
            "ax_bg": "#0A0A0D",
            "line": "#F5F5F7",
            "text": "#F5F5F7",
            "muted": "#A1A1AA",
            "spine": "#27272A",
            "grid": "#27272A",
            "cmap": "magma",
        }
    return {
        "fig_bg": "#FFFFFF",
        "ax_bg": "#F8F9FB",
        "line": "#111318",
        "text": "#111318",
        "muted": "#525866",
        "spine": "#E2E5EC",
        "grid": "#CBD5E1",
        "cmap": "inferno",
    }


def _plot_waveform(y: np.ndarray, sr: int, theme_mode: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pal = _chart_palette(theme_mode)
    max_points = 8000
    if y.size > max_points:
        step = max(1, y.size // max_points)
        y_plot = y[::step]
        times = np.linspace(0.0, y.size / sr, num=y_plot.size)
    else:
        y_plot = y
        times = np.arange(y.size) / sr

    fig, ax = plt.subplots(figsize=(6.5, 2.8), facecolor=pal["fig_bg"])
    ax.set_facecolor(pal["ax_bg"])
    ax.plot(times, y_plot, color=pal["line"], linewidth=0.75)
    ax.set_title("Audio Waveform", color=pal["text"], fontsize=10, fontweight="bold", pad=8)
    ax.set_xlabel("Time (s)", color=pal["muted"], fontsize=8.5)
    ax.set_ylabel("Amplitude", color=pal["muted"], fontsize=8.5)
    ax.tick_params(colors=pal["muted"], labelsize=8)
    for spine in ax.spines.values():
        spine.set_color(pal["spine"])
    ax.grid(alpha=0.35, color=pal["grid"])
    fig.tight_layout()
    return fig


def _plot_logmel(feat: np.ndarray, sr: int, hop: int, theme_mode: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pal = _chart_palette(theme_mode)
    fig, ax = plt.subplots(figsize=(6.5, 2.8), facecolor=pal["fig_bg"])
    ax.set_facecolor(pal["ax_bg"])
    im = ax.imshow(
        feat,
        origin="lower",
        aspect="auto",
        cmap=pal["cmap"],
        extent=[0, feat.shape[1] * hop / sr, 0, feat.shape[0]],
    )
    ax.set_title("Log-Mel Spectrogram (Model Input)", color=pal["text"], fontsize=10, fontweight="bold", pad=8)
    ax.set_xlabel("Time (s)", color=pal["muted"], fontsize=8.5)
    ax.set_ylabel("Mel Bin", color=pal["muted"], fontsize=8.5)
    ax.tick_params(colors=pal["muted"], labelsize=8)
    for spine in ax.spines.values():
        spine.set_color(pal["spine"])
    cbar = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.03)
    cbar.ax.tick_params(colors=pal["muted"], labelsize=7.5)
    cbar.set_label("Norm. dB", color=pal["muted"], fontsize=8)
    fig.tight_layout()
    return fig


def _plot_segment_timeline(probs: list, times: list, theme_mode: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pal = _chart_palette(theme_mode)
    mids = [(s + e) * 0.5 for s, e in times]
    pcts = [p * 100.0 for p in probs]

    fig, ax = plt.subplots(figsize=(10.0, 2.4), facecolor=pal["fig_bg"])
    ax.set_facecolor(pal["ax_bg"])
    ax.plot(mids, pcts, color=pal["line"], marker="o", markersize=4, linewidth=1.6)
    ax.axhline(50.0, color="#F59E0B", linestyle="--", linewidth=1.1, alpha=0.9, label="50% Threshold")
    ax.fill_between(mids, pcts, 0, color=pal["line"], alpha=0.09)
    ax.set_ylim(0, 105)
    ax.set_title("Segment-by-Segment Deepfake Probability (4.0s Sliding Windows)", color=pal["text"], fontsize=10, fontweight="bold", pad=8)
    ax.set_xlabel("Window Center Time (s)", color=pal["muted"], fontsize=8.5)
    ax.set_ylabel("Fake Prob. (%)", color=pal["muted"], fontsize=8.5)
    ax.tick_params(colors=pal["muted"], labelsize=8)
    for spine in ax.spines.values():
        spine.set_color(pal["spine"])
    ax.grid(alpha=0.35, color=pal["grid"])
    ax.legend(loc="upper right", frameon=False, labelcolor="#F59E0B", fontsize=8)
    fig.tight_layout()
    return fig


def _render_results(analysis: Dict, theme_mode: str) -> None:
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
            <strong>Source SR:</strong> {meta['sample_rate']} Hz &nbsp;|&nbsp;
            <strong>Segments:</strong> {res['segment_count']} &times; 4.0s &nbsp;|&nbsp;
            <strong>Peak Window:</strong> {res['peak_prob']*100:.1f}% ({peak_start:.1f}s–{peak_end:.1f}s) &nbsp;|&nbsp;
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
        fig_w = _plot_waveform(analysis["waveform"], analysis["waveform_sr"], theme_mode)
        st.pyplot(fig_w, use_container_width=True)
        plt.close(fig_w)
    with v2:
        fig_m = _plot_logmel(analysis["feat"], analysis["model_sr"], analysis["hop_length"], theme_mode)
        st.pyplot(fig_m, use_container_width=True)
        plt.close(fig_m)

    if res["segment_count"] > 1:
        fig_t = _plot_segment_timeline(res["segment_probs"], res["segment_times"], theme_mode)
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


def _render_detection_section(bundle, db_path: Path, theme_mode: str) -> None:
    st.markdown(
        """
        <div class="section-header">
            <div class="section-kicker">Stage 02 · Audio Detection Studio</div>
            <h2 class="section-title">Upload or Record Speech for Forensic Scoring</h2>
        </div>
        <div class="grid-4" style="margin-bottom:1.1rem;">
            <div class="ed-card">
                <div class="ed-kicker">Containers</div>
                <div class="ed-body">WAV · FLAC · MP3 · MPEG · OGG · M4A · AAC</div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">Bounds</div>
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
    sample_dir = ROOT / "samples" / "ai_voices"
    sample_files = sorted(sample_dir.glob("*.wav")) if sample_dir.exists() else []

    thresh_mode = st.radio(
        "Detection Calibration",
        ["Balanced EER (0.2093 · Max Accuracy)", "High Precision (0.5000 · Strict)"],
        horizontal=True,
        key="studio_thresh_mode",
    )
    active_threshold = 0.2093 if "0.2093" in thresh_mode else 0.50

    input_source = st.radio(
        "Input Source",
        ["📁 Upload Audio File", "🎙️ Record Microphone", "🤖 10 Sample AI Voices"],
        horizontal=True,
        key="studio_input_source",
    )

    raw_bytes = None
    raw_name = None

    if input_source == "📁 Upload Audio File":
        uploaded = st.file_uploader(
            f"Upload Audio Recording (Max {max_mb} MB · Max {int(MAX_DURATION_SEC)}s · {', '.join(e.upper() for e in ACCEPTED_EXTS)})",
            type=ACCEPTED_EXTS,
            key="studio_file_uploader",
            help="Uploaded audio is processed in a private temporary file and deleted immediately after analysis.",
        )
        if uploaded is not None:
            raw_bytes = bytes(uploaded.getbuffer())
            raw_name = getattr(uploaded, "name", None) or "upload.wav"
    elif input_source == "🎙️ Record Microphone":
        mic_audio = st.audio_input(
            "Record a voice sample directly from your device microphone",
            key="studio_mic_input",
        )
        if mic_audio is not None:
            raw_bytes = bytes(mic_audio.getbuffer())
            raw_name = getattr(mic_audio, "name", None) or "mic_recording.wav"
    else:
        if sample_files:
            chosen_name = st.selectbox(
                "Pick one of 10 verified AI-synthesized voice clips",
                ["— Select a sample AI voice —"] + [p.name for p in sample_files],
                key="studio_sample_select",
            )
            if chosen_name != "— Select a sample AI voice —":
                selected_sample = sample_dir / chosen_name
                raw_bytes = selected_sample.read_bytes()
                raw_name = selected_sample.name
        else:
            st.caption("No sample clips found in `samples/ai_voices/`.")

    if raw_bytes is None:
        st.info("Select an audio file, record your mic, or pick one of the **10 Sample AI Voices** above to unlock Stage 03 Results.")
        with st.expander("What each verdict means"):
            st.markdown(
                "- **REAL (Genuine Human)**: Acoustic and harmonic patterns across the 4.0s windows align with natural human speech.\n"
                "- **FAKE (AI-Generated)**: Sliding windows detected vocoder/TTS spectro-temporal artefacts above the active threshold (`20.93%` EER-calibrated by default, or `50.0%` strict).\n"
                "- **Confidence Percentage**: Model probability of the predicted class; always inspect the segment timeline for localized spikes."
            )
        return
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
                    result = predict_waveform_segments(bundle, model_wave, threshold=active_threshold)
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
        st.session_state["unlocked_stage"] = max(st.session_state.get("unlocked_stage", 1), 4)

    last = st.session_state.get("last_analysis")
    if last and last.get("upload_sig") == (clean_name, len(raw_bytes)):
        st.markdown(
            """
            <div class="section-header">
                <div class="section-kicker">Stage 03 · Forensic Results &amp; Spectroscopy</div>
                <h2 class="section-title">Classification &amp; Time–Frequency Breakdown</h2>
            </div>
            """,
            unsafe_allow_html=True,
        )
        _render_results(last, theme_mode)


def _render_history_section(db_path: Path) -> None:
    st.markdown(
        """
        <div class="section-header">
            <div class="section-kicker">Stage 04 · Session Audit Log</div>
            <h2 class="section-title">Analysis History &amp; CSV Export</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        "Metadata is stored in a session-scoped SQLite database. Uploaded audio recordings are never retained."
    )

    entries = list_entries(db_path)
    if not entries:
        st.info("No analyses recorded in this session yet. Analyze an audio clip in Stage 02 to populate history.")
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

    st.markdown("<div style='height:0.4rem'></div>", unsafe_allow_html=True)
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


def _render_architecture_section(bundle) -> None:
    import math
    import torch

    model = bundle.model
    audio_cfg = bundle.audio_cfg
    feat_cfg = bundle.feat_cfg
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)

    st.markdown(
        """
        <div class="section-header">
            <div class="section-kicker">Stage 05 · Backend Architecture &amp; Technical Specifications</div>
            <h2 class="section-title">SpecNetCNN Signal Processing &amp; Live Introspection</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        **VoxGuard AI** ([`SURYA00714/deepfake-voice-detection-voxguard`](https://github.com/SURYA00714/deepfake-voice-detection-voxguard))
        executes a deterministic PyTorch **SpecNetCNN** audio-forensics pipeline (`models/best_model.pt`)
        with zero external inference APIs.
        """
    )

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Model Parameters", f"{total_params:,}")
    k2.metric("Trainable Params", f"{trainable_params:,}")
    k3.metric("Input Sample Rate", f"{audio_cfg.sample_rate:,} Hz")
    k4.metric("Mel Filterbanks", f"{feat_cfg.n_mels} bins")

    st.subheader("Interactive Sliding-Window & Live CPU Tensor Benchmark")
    sim_dur = st.slider("Simulated Clip Duration (seconds)", min_value=1.0, max_value=60.0, value=8.0, step=0.5, key="arch_sim_dur")
    win_sec = audio_cfg.num_samples / audio_cfg.sample_rate
    hop_sec = win_sec / 2.0
    n_windows = 1 if sim_dur <= win_sec else 1 + math.ceil((sim_dur - win_sec) / hop_sec)
    n_frames = 1 + audio_cfg.num_samples // feat_cfg.hop_length

    s1, s2, s3 = st.columns(3)
    s1.metric("Sliding Windows", f"{n_windows}")
    s2.metric("Batch Tensor Shape", f"({n_windows}, 1, {feat_cfg.n_mels}, {n_frames})")
    s3.metric("Window / Hop", f"{win_sec:.1f}s / {hop_sec:.1f}s")

    if st.button("Run Live CPU Tensor Benchmark →", key="arch_bench_btn", type="primary"):
        t0 = time.perf_counter()
        dummy = torch.randn(n_windows, 1, feat_cfg.n_mels, n_frames)
        with torch.inference_mode():
            logits = model(dummy)
            probs = torch.softmax(logits, dim=-1)
        dt_ms = (time.perf_counter() - t0) * 1000.0
        st.success(f"Executed real PyTorch forward pass on `{tuple(dummy.shape)}` in **{dt_ms:.2f} ms** on CPU (output shape `{tuple(probs.shape)}`).")

    st.markdown(
        """
        <div class="grid-4" style="margin:1rem 0 1.35rem 0;">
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
        st.subheader("Holdout Evaluation Metrics (Fake-or-Real Dataset)")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Test Accuracy", f"{metrics['accuracy']*100:.2f}%")
        m2.metric("Equal Error Rate (EER)", f"{metrics['eer']*100:.2f}%")
        m3.metric("Genuine Accuracy", f"{metrics['per_class_accuracy']['Genuine']*100:.2f}%")
        m4.metric("Deepfake Accuracy", f"{metrics['per_class_accuracy']['Deepfake']*100:.2f}%")

    st.subheader("DSP & Feature Extraction Specifications")
    st.table(
        [
            {"Parameter": "Sample Rate", "Value": "16,000 Hz (mono)", "Technical Role": "Uniform Nyquist range (0–8 kHz) across all codecs"},
            {"Parameter": "Window / Hop", "Value": "4.0s (64,000 samples) · 2.0s hop", "Technical Role": "Captures localized TTS/vocoder artefacts in long clips"},
            {"Parameter": "STFT Config", "Value": "n_fft=1024 · hop_length=256 · win=1024", "Technical Role": "Produces 251 time frames per 4.0s window"},
            {"Parameter": "Mel Filterbank", "Value": "128 bins · 20–8,000 Hz · top_db=80.0", "Technical Role": "Highlights harmonic smoothing & phase discontinuities"},
            {"Parameter": "Normalization", "Value": "(X − μ) / (σ + 1e-6)", "Technical Role": "Per-clip Z-score removes microphone gain & loudness bias"},
            {"Parameter": "Aggregation", "Value": "Top-K Mean (k ≤ 3 windows)", "Technical Role": "Surfaces peak synthetic segments without inflating false positives"},
        ]
    )

    st.subheader("SpecNetCNN Layer Specification")
    st.table(
        [
            {"Stage": "ConvBlock 1", "Configuration": "Conv2d(1→32, 3×3) ×2 · BN · ReLU · MaxPool(2) · Dropout2d(0.3)", "Output Shape": "(B, 32, 64, 125)"},
            {"Stage": "ConvBlock 2", "Configuration": "Conv2d(32→64, 3×3) ×2 · BN · ReLU · MaxPool(2) · Dropout2d(0.3)", "Output Shape": "(B, 64, 32, 62)"},
            {"Stage": "ConvBlock 3", "Configuration": "Conv2d(64→128, 3×3) ×2 · BN · ReLU · MaxPool(2) · Dropout2d(0.3)", "Output Shape": "(B, 128, 16, 31)"},
            {"Stage": "ConvBlock 4", "Configuration": "Conv2d(128→128, 3×3) ×2 · BN · ReLU · MaxPool(2) · Dropout2d(0.3)", "Output Shape": "(B, 128, 8, 15)"},
            {"Stage": "Global Pool & Head", "Configuration": "AdaptiveAvgPool2d(1) → Linear(128→64) → ReLU → Dropout(0.3) → Linear(64→2)", "Output Shape": "(B, 2) Logits"},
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


def _render_security_section() -> None:
    st.subheader("Security, Privacy & Validated Container Signatures")
    st.markdown(
        """
        <div class="grid-4" style="margin:0.65rem 0 1.25rem 0;">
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
    st.table(
        [
            {"Format": "WAV", "Magic Header": "RIFF....WAVE", "Max Size": "15 MB", "Duration": "0.1s – 120s"},
            {"Format": "FLAC", "Magic Header": "fLaC", "Max Size": "15 MB", "Duration": "0.1s – 120s"},
            {"Format": "MP3", "Magic Header": "ID3 / 0xFF 0xE0+", "Max Size": "15 MB", "Duration": "0.1s – 120s"},
            {"Format": "MPEG", "Magic Header": "ID3 / 0xFF 0xE0+ / 0x000001BA", "Max Size": "15 MB", "Duration": "0.1s – 120s"},
            {"Format": "OGG", "Magic Header": "OggS", "Max Size": "15 MB", "Duration": "0.1s – 120s"},
            {"Format": "M4A", "Magic Header": "....ftyp", "Max Size": "15 MB", "Duration": "0.1s – 120s"},
            {"Format": "AAC", "Magic Header": "0xFFF ADTS / ftyp", "Max Size": "15 MB", "Duration": "0.1s – 120s"},
        ]
    )
    st.markdown(
        f'<div class="disclaimer-box"><strong>Forensic Disclaimer:</strong> {DISCLAIMER_TEXT}</div>',
        unsafe_allow_html=True,
    )

    st.subheader("Live Magic-Byte & Container Validator Sandbox")
    sec_cols = st.columns([2, 1])
    sec_file = sec_cols[0].file_uploader(
        "Drop any file to inspect its binary magic header & validation result",
        key="sec_probe_upload",
    )
    if sec_cols[1].button("Test Spoofed .wav Header", key="sec_spoof_test", use_container_width=True):
        spoof_bytes = b"<html><script>alert(1)</script></html>"
        try:
            validate_upload_bytes(spoof_bytes, "fake_payload.wav")
        except AudioValidationError as exc:
            st.error(f"Blocked spoofed file (`fake_payload.wav`): {exc}")
            st.code(f"Hex header: {spoof_bytes[:16].hex(' ')}", language="text")

    if sec_file is not None:
        raw_probe = sec_file.getvalue()
        st.code(f"Filename: {sec_file.name}\nSize: {len(raw_probe):,} bytes\nFirst 16 bytes (hex): {raw_probe[:16].hex(' ')}", language="text")
        try:
            safe_probe, suffix_probe = validate_upload_bytes(raw_probe, sec_file.name)
            st.success(f"Container header verified for `{safe_probe}` (`{suffix_probe}`).")
        except AudioValidationError as exc:
            st.error(f"Rejected by Ingestion Guard: {exc}")


def _render_home_page(theme_mode: str, pages_map: Dict[str, st.Page]) -> None:
    metrics = load_eval_metrics()
    acc_str = f"{metrics['accuracy']*100:.2f}%" if metrics else "92.27%"
    eer_str = f"{metrics['eer']*100:.2f}%" if metrics else "5.53%"
    samples_str = f"{metrics['n_samples']:,}" if metrics else "4,634"

    render_conicorn_3d_stage(acc_str=acc_str, eer_str=eer_str, theme_mode=theme_mode)

    _, c1, c2, _ = st.columns([1.4, 1.6, 1.6, 1.4])
    with c1:
        if st.button("Start Forensic Scan →", key="hero_unlock_studio", type="primary", use_container_width=True):
            st.switch_page(pages_map["studio"], query_params={"theme": theme_mode})
    with c2:
        if st.button("Open Acoustic Lab →", key="hero_unlock_lab", type="secondary", use_container_width=True):
            st.switch_page(pages_map["lab"], query_params={"theme": theme_mode})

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
            <p class="section-sub">Every audio clip passes through deterministic validation, 128-bin spectroscopy, and local PyTorch scoring.</p>
        </div>
        <div class="grid-3">
            <div class="ed-card">
                <div class="ed-kicker">01 · Ingestion</div>
                <div class="ed-title">Magic-Byte Validation</div>
                <div class="ed-body">Verifies binary headers (WAV, FLAC, MP3, OGG, M4A, AAC), enforces 15 MB / 0.1s–120s bounds, and deletes temp files immediately.</div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">02 · Spectroscopy</div>
                <div class="ed-title">128-Bin Log-Mel Map</div>
                <div class="ed-body">Resamples to 16 kHz mono and extracts instance-normalized Log-Mel spectrograms across 4.0s sliding windows (2.0s hop).</div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">03 · Inference</div>
                <div class="ed-title">SpecNetCNN Scoring</div>
                <div class="ed-body">4-block 2D CNN evaluates windows in a single CPU batch, surfacing peak synthetic timestamps and calibrated probabilities.</div>
            </div>
        </div>

        <div class="section-header">
            <div class="section-kicker">02 · Platform Modules</div>
            <h2 class="section-title">Explore All 11 Dedicated Pages</h2>
            <p class="section-sub">Open the top-left <strong>☰ Menu</strong> anytime to jump between forensics, introspection, study documentation, and free cloud deployment.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    m_cols = st.columns(4)
    quick_links = [
        ("studio", "Detection Studio"),
        ("lab", "Acoustic Lab"),
        ("study", "Study Guide"),
        ("deploy", "Cloud Deploy"),
    ]
    for idx, (slug, lbl) in enumerate(quick_links):
        with m_cols[idx]:
            st.page_link(pages_map[slug], label=f"{lbl} →", query_params={"theme": theme_mode}, use_container_width=True)


def main() -> None:
    db_path = _init_session()
    theme_mode = st.session_state.get("theme", "light")
    inject_global_styles(theme_mode)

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

    pages_map: Dict[str, st.Page] = {}

    def _pg_home() -> None:
        _render_home_page(theme_mode, pages_map)

    def _pg_studio() -> None:
        _render_submenu(pages_map, FORENSICS_SUITE, theme_mode)
        _render_detection_section(bundle, db_path, theme_mode)

    def _pg_lab() -> None:
        _render_submenu(pages_map, FORENSICS_SUITE, theme_mode)
        render_lab_page(bundle, theme_mode, _chart_palette, _plot_logmel)

    def _pg_compare() -> None:
        _render_submenu(pages_map, FORENSICS_SUITE, theme_mode)
        render_compare_page(bundle, theme_mode, _plot_logmel)

    def _pg_history() -> None:
        _render_submenu(pages_map, OPS_SUITE, theme_mode)
        _render_history_section(db_path)

    def _pg_model() -> None:
        _render_submenu(pages_map, MODEL_SUITE, theme_mode)
        _render_architecture_section(bundle)

    def _pg_benchmarks() -> None:
        _render_submenu(pages_map, MODEL_SUITE, theme_mode)
        render_benchmarks_page(load_eval_metrics(), FIGURES_DIR)

    def _pg_security() -> None:
        _render_submenu(pages_map, OPS_SUITE, theme_mode)
        _render_security_section()

    def _pg_guide() -> None:
        _render_submenu(pages_map, OPS_SUITE, theme_mode)
        render_guide_page()

    def _pg_study() -> None:
        _render_submenu(pages_map, OPS_SUITE, theme_mode)
        render_study_guide_page()

    def _pg_deploy() -> None:
        _render_submenu(pages_map, OPS_SUITE, theme_mode)
        render_deploy_guide_page()

    pages_map = {
        "home": st.Page(_pg_home, title="Home", url_path="home", default=True),
        "studio": st.Page(_pg_studio, title="Studio", url_path="studio"),
        "lab": st.Page(_pg_lab, title="Acoustic Lab", url_path="lab"),
        "compare": st.Page(_pg_compare, title="Compare", url_path="compare"),
        "history": st.Page(_pg_history, title="History", url_path="history"),
        "model": st.Page(_pg_model, title="Model", url_path="model"),
        "benchmarks": st.Page(_pg_benchmarks, title="Benchmarks", url_path="benchmarks"),
        "security": st.Page(_pg_security, title="Security", url_path="security"),
        "guide": st.Page(_pg_guide, title="Guide", url_path="guide"),
        "study": st.Page(_pg_study, title="Study Guide", url_path="study"),
        "deploy": st.Page(_pg_deploy, title="Cloud Deploy", url_path="deploy"),
    }

    nav_groups = [
        ("OVERVIEW", [("home", "Home")]),
        ("FORENSICS SUITE", FORENSICS_SUITE),
        ("MODEL & EVALUATION", MODEL_SUITE),
        ("TRUST & OPERATIONS", OPS_SUITE),
    ]

    current_page = st.navigation(list(pages_map.values()), position="hidden")
    _render_navbar(pages_map, nav_groups)
    current_page.run()


if __name__ == "__main__":
    main()
