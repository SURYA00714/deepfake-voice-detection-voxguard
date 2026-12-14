"""
Additional dedicated multi-page modules for VoxGuard Acoustic Forensics:
- Acoustic Lab (uploaded audio or live 16 kHz signal synthesizer + SpecNetCNN scoring)
- Compare Clips (side-by-side A/B SpecNetCNN scoring, spectrograms & delta)
- Benchmarks (verified evaluation metrics, confusion breakdown & figures)
- Field Guide (interactive CLI command builder, thresholds & vocoder cues)
"""
from __future__ import annotations

import io
import wave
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


def _synthesize_test_wave(preset: str, duration_sec: float, sr: int = 16000) -> np.ndarray:
    """Generate deterministic 16 kHz mono calibration waveforms for Acoustic Lab."""
    t = np.linspace(0.0, duration_sec, int(sr * duration_sec), endpoint=False, dtype=np.float32)
    if preset == "Harmonic Formant Sweep":
        f0 = 140.0 + 35.0 * np.sin(2.0 * np.pi * 1.2 * t)
        phase = 2.0 * np.pi * np.cumsum(f0) / sr
        y = 0.42 * np.sin(phase) + 0.22 * np.sin(2.0 * phase) + 0.12 * np.sin(5.0 * phase) + 0.06 * np.sin(14.0 * phase)
    elif preset == "High-Cut Vocoder Sim":
        y = 0.45 * np.sin(2.0 * np.pi * 220.0 * t) + 0.25 * np.sin(2.0 * np.pi * 660.0 * t)
    else:
        y = 0.50 * np.sin(2.0 * np.pi * 440.0 * t)
    return np.clip(y, -0.95, 0.95).astype(np.float32)


def _waveform_to_wav_bytes(y: np.ndarray, sr: int = 16000) -> bytes:
    pcm = (np.clip(y, -1.0, 1.0) * 32767.0).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return buf.getvalue()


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
    bundle,
    theme_mode: str,
    palette_fn: Callable[[str], Dict[str, str]],
    plot_logmel_fn: Callable,
) -> None:
    st.markdown(
        """
        <div class="section-header" style="margin-top:0.2rem;">
            <div class="section-kicker">Forensics Suite · Acoustic Lab</div>
            <h2 class="section-title">Signal Spectroscopy &amp; Band Energy Explorer</h2>
            <p class="section-sub">Inspect 128-bin Log-Mel energy distribution, spectral centroid, zero-crossing rate, and live SpecNetCNN scoring on uploaded or synthesized audio.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    source_mode = st.radio(
        "Signal Source",
        ["Upload Audio File", "Built-in 16 kHz Signal Synthesizer"],
        horizontal=True,
        key="lab_source_mode",
    )

    y: Optional[np.ndarray] = None
    sr: int = 16000
    audio_bytes: Optional[bytes] = None
    clip_label = ""
    audio_fmt = "audio/wav"

    if source_mode == "Upload Audio File":
        uploaded = st.file_uploader(
            "Upload audio to inspect spectral bands (WAV, FLAC, MP3, MPEG, OGG, M4A, AAC)",
            type=ACCEPTED_EXTS,
            key="lab_uploader",
        )
        if uploaded is None:
            st.info("Upload an audio clip or switch to **Built-in 16 kHz Signal Synthesizer** to test live spectroscopy.")
            return
        audio_bytes = uploaded.getvalue()
        try:
            safe_name, suffix = validate_upload_bytes(audio_bytes, uploaded.name)
            with temporary_audio_file(audio_bytes, suffix) as tmp_path:
                meta, y, sr = inspect_audio_file(tmp_path, safe_name, len(audio_bytes))
            clip_label = f"`{safe_name}` ({meta.duration_sec:.2f}s · {sr} Hz · {y.size:,} samples)"
            audio_fmt = f"audio/{suffix.lstrip('.')}"
        except AudioValidationError as exc:
            st.error(f"Audio validation failed: {exc}")
            return
    else:
        c_p, c_d = st.columns([2, 1])
        preset = c_p.selectbox(
            "Waveform Preset",
            ["Harmonic Formant Sweep", "High-Cut Vocoder Sim", "Pure 440 Hz Reference"],
            key="lab_synth_preset",
        )
        dur = c_d.slider("Duration (s)", min_value=2.0, max_value=8.0, value=4.0, step=0.5, key="lab_synth_dur")
        y = _synthesize_test_wave(preset, dur, sr=16000)
        audio_bytes = _waveform_to_wav_bytes(y, sr=16000)
        clip_label = f"Synthesized `{preset}` ({dur:.1f}s · 16,000 Hz · {y.size:,} samples)"

    st.audio(audio_bytes, format=audio_fmt)
    profile = _compute_band_profile(y, sr)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Low Band (0-1 kHz)", f"{profile['low_pct']:.1f}%")
    c2.metric("Spectral Centroid", f"{profile['centroid_hz']:.0f} Hz")
    c3.metric("Zero-Crossing Rate", f"{profile['zcr']:.4f}")
    c4.metric("RMS Amplitude", f"{profile['rms']:.4f}")

    st.caption(f"Inspecting {clip_label}")
    st.pyplot(_plot_band_chart(profile, theme_mode, palette_fn), use_container_width=True)

    audio_cfg = AudioConfig(sample_rate=sr)
    feat_cfg = FeatureConfig()
    feat = waveform_to_logmel(fix_length(y, audio_cfg.num_samples), audio_cfg, feat_cfg)
    st.pyplot(plot_logmel_fn(feat, sr, feat_cfg.hop_length, theme_mode), use_container_width=True)

    if st.button("Score This Signal with SpecNetCNN →", key="lab_score_btn", type="primary", use_container_width=True):
        res = predict_waveform_segments(bundle, y, orig_sr=sr)
        verdict = "FAKE" if res["label_name"] == "Deepfake" else "REAL"
        badge = "verdict-fake" if verdict == "FAKE" else "verdict-real"
        st.markdown(
            f'<div class="ed-card"><span class="verdict-pill {badge}">{verdict} · {res["confidence"]*100:.1f}%</span>'
            f' &nbsp; P(FAKE): <b>{res["p_deepfake"]*100:.2f}%</b> · P(REAL): <b>{res["p_genuine"]*100:.2f}%</b>'
            f' · Windows: <b>{res["segment_count"]}</b></div>',
            unsafe_allow_html=True,
        )


def render_compare_page(bundle, theme_mode: str, plot_logmel_fn: Callable) -> None:
    st.markdown(
        """
        <div class="section-header" style="margin-top:0.2rem;">
            <div class="section-kicker">Forensics Suite · A/B Verification</div>
            <h2 class="section-title">Side-by-Side Clip Comparison</h2>
            <p class="section-sub">Upload two recordings (e.g., original reference vs. suspected voice clone) to compare SpecNetCNN probabilities and Log-Mel spectrograms side-by-side.</p>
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
                safe_name, suffix = validate_upload_bytes(raw, fobj.name)
                with temporary_audio_file(raw, suffix) as tmp:
                    meta, y, sr = inspect_audio_file(tmp, safe_name, len(raw))
                res = predict_waveform_segments(bundle, y, orig_sr=sr)
                results.append((label, safe_name, y, sr, meta, res, None))
            except AudioValidationError as exc:
                results.append((label, fobj.name, None, 16000, None, None, str(exc)))

        if all(item[6] is None for item in results):
            p_a = results[0][5]["p_deepfake"]
            p_b = results[1][5]["p_deepfake"]
            delta_pp = abs(p_a - p_b) * 100.0
            st.metric("Synthetic Probability Delta |A − B|", f"{delta_pp:.2f} pp")

        audio_cfg = AudioConfig(sample_rate=16000)
        feat_cfg = FeatureConfig()
        out_cols = st.columns(2)
        for idx, (label, name, y, sr, meta, res, err) in enumerate(results):
            with out_cols[idx]:
                if err:
                    st.error(f"{label} (`{name}`): {err}")
                    continue
                verdict = "FAKE" if res["label_name"] == "Deepfake" else "REAL"
                badge_cls = "verdict-fake" if verdict == "FAKE" else "verdict-real"
                st.markdown(
                    f"""
                    <div class="ed-card">
                        <div class="ed-kicker">{label} · {name}</div>
                        <div style="margin:0.45rem 0;">
                            <span class="verdict-pill {badge_cls}">{verdict} · {res['confidence']*100:.1f}%</span>
                        </div>
                        <div class="ed-body">
                            P(FAKE): <b>{res['p_deepfake']*100:.2f}%</b> ·
                            P(REAL): <b>{res['p_genuine']*100:.2f}%</b><br/>
                            Duration: <b>{meta.duration_sec:.2f}s</b> ·
                            Windows: <b>{res['segment_count']}</b> ·
                            Peak Fake: <b>{res['peak_prob']*100:.1f}%</b>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                feat = waveform_to_logmel(fix_length(y, audio_cfg.num_samples), audio_cfg, feat_cfg)
                st.pyplot(plot_logmel_fn(feat, sr, feat_cfg.hop_length, theme_mode), use_container_width=True)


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

    cm = metrics.get("confusion_matrix")
    if cm and len(cm) == 2:
        st.subheader("Confusion Matrix Breakdown")
        st.table(
            [
                {"Actual \\ Predicted": "Genuine (Real)", "Predicted Genuine": cm[0][0], "Predicted Deepfake": cm[0][1]},
                {"Actual \\ Predicted": "Deepfake (Fake)", "Predicted Genuine": cm[1][0], "Predicted Deepfake": cm[1][1]},
            ]
        )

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
            <h2 class="section-title">Forensic Interpretation &amp; Interactive CLI Builder</h2>
            <p class="section-sub">Configure offline CLI inference commands, interpret sliding-window probabilities, and review vocoder artifact patterns.</p>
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
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Interactive CLI Command Builder")
    c1, c2 = st.columns(2)
    audio_arg = c1.text_input("Audio File Path", value="samples/clip.wav", key="guide_audio")
    model_arg = c2.text_input("Checkpoint Path", value="models/best_model.pt", key="guide_model")
    cmd = f"python src/predict.py --audio {audio_arg} --model {model_arg}"
    st.code(cmd, language="bash")
    st.code(f"python src/evaluate.py --model {model_arg}", language="bash")
