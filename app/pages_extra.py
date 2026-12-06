"""
Additional dedicated multi-page modules for VoxGuard Acoustic Forensics:
- Acoustic Lab (128-bin Log-Mel band energy & spectral diagnostics)
- Compare Clips (side-by-side A/B SpecNetCNN scoring)
- Benchmarks (verified evaluation metrics & ROC/confusion figures)
- Field Guide (forensic threshold interpretation & CLI reference)
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict, Optional

import numpy as np
import streamlit as st

from app.audio_utils import (
    ALLOWED_EXTENSIONS,
    AudioValidationError,
    inspect_audio_file,
    temporary_audio_file,
    validate_upload_bytes,
)
from src.config import AudioConfig, FeatureConfig
from src.features import fix_length, waveform_to_logmel
from src.predict import predict_waveform_segments

ACCEPTED_EXTS = sorted(ext.lstrip(".") for ext in ALLOWED_EXTENSIONS)


def _compute_band_profile(y: np.ndarray, sr: int) -> Dict[str, float]:
    """Compute spectral band energy shares and time-domain statistics."""
    import librosa

    n_fft = 1024
    stft_mag = np.abs(librosa.stft(y, n_fft=n_fft, hop_length=256)) ** 2
    freqs = librosa.fft_frequencies(sr=sr, n_fft=n_fft)
    total_energy = float(np.sum(stft_mag)) + 1e-12

    low_mask = (freqs >= 0) & (freqs < 1000)
    mid_mask = (freqs >= 1000) & (freqs < 4000)
    high_mask = freqs >= 4000

    centroid = float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr)))
    zcr = float(np.mean(librosa.feature.zero_crossing_rate(y=y)))
    rms = float(np.sqrt(np.mean(y**2)))

    return {
        "low_pct": 100.0 * float(np.sum(stft_mag[low_mask, :])) / total_energy,
        "mid_pct": 100.0 * float(np.sum(stft_mag[mid_mask, :])) / total_energy,
        "high_pct": 100.0 * float(np.sum(stft_mag[high_mask, :])) / total_energy,
        "centroid_hz": centroid,
        "zcr": zcr,
        "rms": rms,
    }


def _plot_band_chart(profile: Dict[str, float], theme_mode: str, palette_fn: Callable[[str], Dict[str, str]]):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pal = palette_fn(theme_mode)
    fig, ax = plt.subplots(figsize=(7.2, 2.4), dpi=130)
    fig.patch.set_facecolor(pal["fig_bg"])
    ax.set_facecolor(pal["ax_bg"])

    bands = ["Low (0-1 kHz)", "Mid (1-4 kHz)", "High (4-8 kHz)"]
    values = [profile["low_pct"], profile["mid_pct"], profile["high_pct"]]
    colors = ["#2563EB", "#16A34A", "#D97706"] if theme_mode == "light" else ["#60A5FA", "#34D399", "#FBBF24"]

    bars = ax.barh(bands, values, color=colors, height=0.52)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Spectral Energy Share (%)", color=pal["muted"], fontsize=9)
    ax.tick_params(colors=pal["muted"], labelsize=8.5)
    for bar, val in zip(bars, values):
        ax.text(min(val + 2.0, 92.0), bar.get_y() + bar.get_height() / 2, f"{val:.1f}%", va="center", color=pal["text"], fontsize=8.5)
    for spine in ax.spines.values():
        spine.set_color(pal["spine"])
    ax.grid(axis="x", color=pal["grid"], alpha=0.45, linewidth=0.5)
    fig.tight_layout()
    return fig


def render_lab_page(
    theme_mode: str,
    palette_fn: Callable[[str], Dict[str, str]],
    plot_logmel_fn: Callable,
) -> None:
    st.markdown(
        """
        <div class="section-header" style="margin-top:0.2rem;">
            <div class="section-kicker">Forensics Suite · Acoustic Lab</div>
            <h2 class="section-title">Signal Spectroscopy &amp; Band Energy Explorer</h2>
            <p class="section-sub">Inspect 128-bin Log-Mel energy distribution, spectral centroid, zero-crossing rate, and high-frequency vocoder roll-off.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded = st.file_uploader(
        "Upload audio to inspect spectral bands (WAV, FLAC, MP3, OGG, M4A, AAC)",
        type=ACCEPTED_EXTS,
        key="lab_uploader",
    )

    if uploaded is None:
        st.info("Upload an audio recording above to inspect its 16 kHz spectral band energy and 128-bin Log-Mel distribution.")
        return

    raw_bytes = uploaded.getvalue()
    try:
        safe_name, suffix = validate_upload_bytes(uploaded.name, raw_bytes)
        with temporary_audio_file(raw_bytes, suffix) as tmp_path:
            y, sr, meta = inspect_audio_file(tmp_path)
    except AudioValidationError as exc:
        st.error(f"Audio validation failed: {exc}")
        return

    st.audio(raw_bytes, format=f"audio/{suffix.lstrip('.')}")
    profile = _compute_band_profile(y, sr)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Duration", f"{meta['duration_sec']:.2f}s")
    c2.metric("Spectral Centroid", f"{profile['centroid_hz']:.0f} Hz")
    c3.metric("Zero-Crossing Rate", f"{profile['zcr']:.4f}")
    c4.metric("RMS Amplitude", f"{profile['rms']:.4f}")

    st.caption(f"Analyzed `{safe_name}` at `{sr} Hz` mono ({meta['n_samples']:,} samples).")
    st.pyplot(_plot_band_chart(profile, theme_mode, palette_fn), use_container_width=True)

    audio_cfg = AudioConfig(sample_rate=sr)
    feat_cfg = FeatureConfig()
    feat = waveform_to_logmel(fix_length(y, audio_cfg.num_samples), audio_cfg, feat_cfg)
    st.pyplot(plot_logmel_fn(feat, sr, feat_cfg.hop_length, theme_mode), use_container_width=True)


def render_compare_page(bundle, theme_mode: str) -> None:
    st.markdown(
        """
        <div class="section-header" style="margin-top:0.2rem;">
            <div class="section-kicker">Forensics Suite · A/B Verification</div>
            <h2 class="section-title">Side-by-Side Clip Comparison</h2>
            <p class="section-sub">Upload two recordings (e.g., original reference vs. suspected voice clone) to compare SpecNetCNN probabilities window by window.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_a, col_b = st.columns(2)
    with col_a:
        file_a = st.file_uploader("Clip A (Reference / Sample 1)", type=ACCEPTED_EXTS, key="cmp_a")
    with col_b:
        file_b = st.file_uploader("Clip B (Suspect / Sample 2)", type=ACCEPTED_EXTS, key="cmp_b")

    if not file_a or not file_b:
        st.info("Upload both Clip A and Clip B to run a side-by-side forensic comparison.")
        return

    if st.button("Compare Both Clips →", type="primary", use_container_width=True):
        results = []
        for label, fobj in (("Clip A", file_a), ("Clip B", file_b)):
            raw = fobj.getvalue()
            try:
                safe_name, suffix = validate_upload_bytes(fobj.name, raw)
                with temporary_audio_file(raw, suffix) as tmp:
                    y, sr, meta = inspect_audio_file(tmp)
                res = predict_waveform_segments(bundle, y, sr)
                results.append((label, safe_name, meta, res, None))
            except AudioValidationError as exc:
                results.append((label, fobj.name, None, None, str(exc)))

        out_cols = st.columns(2)
        for idx, (label, name, meta, res, err) in enumerate(results):
            with out_cols[idx]:
                if err:
                    st.error(f"{label} (`{name}`): {err}")
                    continue
                verdict = res["prediction"]
                badge_cls = "verdict-fake" if verdict == "FAKE" else "verdict-real"
                st.markdown(
                    f"""
                    <div class="ed-card">
                        <div class="ed-kicker">{label} · {name}</div>
                        <div style="margin:0.45rem 0;">
                            <span class="verdict-pill {badge_cls}">{verdict} · {res['confidence']*100:.1f}%</span>
                        </div>
                        <div class="ed-body">
                            P(FAKE): <b>{res['fake_probability']*100:.2f}%</b> ·
                            P(REAL): <b>{res['real_probability']*100:.2f}%</b><br/>
                            Duration: <b>{meta['duration_sec']:.2f}s</b> ·
                            Windows: <b>{res['num_segments']}</b> ·
                            Peak Fake: <b>{res['max_fake_probability']*100:.1f}%</b>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


def render_benchmarks_page(metrics: Optional[Dict], figures_dir: Path) -> None:
    st.markdown(
        """
        <div class="section-header" style="margin-top:0.2rem;">
            <div class="section-kicker">Model &amp; Evaluation · Benchmarks</div>
            <h2 class="section-title">Fake-or-Real Held-Out Test Metrics</h2>
            <p class="section-sub">Verified evaluation metrics loaded directly from <code>reports/metrics.json</code> and held-out test plots.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not metrics:
        st.warning("`reports/metrics.json` was not found in the workspace.")
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Test Accuracy", f"{metrics['accuracy']*100:.2f}%")
    c2.metric("Equal Error Rate", f"{metrics['eer']*100:.2f}%")
    c3.metric("Macro F1", f"{metrics['f1_macro']:.4f}")
    c4.metric("Evaluated Clips", f"{metrics['n_samples']:,}")

    c5, c6, c7, c8 = st.columns(4)
    per_cls = metrics.get("per_class_accuracy", {})
    c5.metric("Genuine Accuracy", f"{per_cls.get('Genuine', 0)*100:.2f}%")
    c6.metric("Deepfake Accuracy", f"{per_cls.get('Deepfake', 0)*100:.2f}%")
    c7.metric("EER Threshold", f"{metrics.get('eer_threshold', 0):.4f}")
    c8.metric("FAR / FRR @ EER", f"{metrics.get('far_at_eer', 0)*100:.2f}%")

    fig_specs = [
        ("roc_curve.png", "ROC Curve & Equal Error Rate"),
        ("confusion_matrix.png", "Held-Out Confusion Matrix"),
        ("training_history.png", "Training & Validation Convergence"),
    ]
    for fname, caption in fig_specs:
        fpath = figures_dir / fname
        if fpath.exists():
            st.image(str(fpath), caption=caption, use_container_width=True)


def render_guide_page() -> None:
    st.markdown(
        """
        <div class="section-header" style="margin-top:0.2rem;">
            <div class="section-kicker">Trust &amp; Operations · Field Guide</div>
            <h2 class="section-title">Forensic Interpretation &amp; CLI Usage</h2>
            <p class="section-sub">How to interpret sliding-window probabilities, recognize synthetic vocoder artifacts, and run offline batch scoring.</p>
        </div>
        <div class="grid-2">
            <div class="ed-card">
                <div class="ed-kicker">01 · Thresholds</div>
                <div class="ed-title">Reading REAL vs. FAKE Confidence</div>
                <div class="ed-body">
                    Each 4.0s window (hop 2.0s) receives a softmax probability. Clips with low P(FAKE) across all windows indicate natural microphone capture; localized spikes often expose spliced or partially cloned segments.
                </div>
            </div>
            <div class="ed-card">
                <div class="ed-kicker">02 · Acoustic Cues</div>
                <div class="ed-title">Common Vocoder Artifacts</div>
                <div class="ed-body">
                    Neural TTS and voice-conversion vocoders frequently leave high-frequency spectral roll-off above 4 kHz, over-smoothed harmonic transitions, and unnatural breath-pause silence floors.
                </div>
            </div>
        </div>
        <div class="ed-card" style="margin-top:0.9rem;">
            <div class="ed-kicker">03 · Local CLI Inference</div>
            <div class="ed-title">Run SpecNetCNN from Terminal</div>
            <div class="ed-body">
                <code>python src/predict.py --audio path/to/clip.wav --model models/best_model.pt</code><br/><br/>
                Evaluate the held-out dataset:<br/>
                <code>python src/evaluate.py --model models/best_model.pt</code>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
