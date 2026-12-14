"""Tests for upload security, SQLite history, model inference, and Streamlit UI."""
from __future__ import annotations

import io
import os
import sys
import wave
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.audio_utils import (  # noqa: E402
    MAX_FILE_SIZE_BYTES,
    AudioValidationError,
    inspect_audio_file,
    temporary_audio_file,
    validate_upload_bytes,
)
from app.history import (  # noqa: E402
    add_entry,
    clear_entries,
    delete_entry,
    get_summary_stats,
    init_db,
    list_entries,
)
from src.features import audio_path_to_feature  # noqa: E402
from src.predict import load_bundle, predict_array, predict_waveform_segments  # noqa: E402


def _make_wav_bytes(freq: float = 220.0, sr: int = 16000, dur: float = 1.5) -> bytes:
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    y = (0.3 * np.sin(2 * np.pi * freq * t) * 32767).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(y.tobytes())
    return buf.getvalue()


def test_validate_and_cleanup_temp_file():
    wav_bytes = _make_wav_bytes()
    clean_name, ext = validate_upload_bytes(wav_bytes, "../evil/test clip.wav")
    assert clean_name == "test_clip.wav"
    assert ext == ".wav"

    captured_path = None
    with temporary_audio_file(wav_bytes, ext) as tmp_path:
        captured_path = tmp_path
        assert os.path.exists(tmp_path)
        meta, y, sr = inspect_audio_file(tmp_path, clean_name, len(wav_bytes))
        assert meta.duration_sec == pytest.approx(1.5, abs=0.05)
        assert sr == 16000
        assert y.ndim == 1 and y.size > 0

    assert captured_path is not None and not os.path.exists(captured_path)


def test_reject_invalid_uploads():
    with pytest.raises(AudioValidationError, match="Unsupported file format"):
        validate_upload_bytes(b"hello", "script.py")

    with pytest.raises(AudioValidationError, match="empty"):
        validate_upload_bytes(b"", "empty.wav")

    with pytest.raises(AudioValidationError, match="valid WAV audio header"):
        validate_upload_bytes(b"NOT_A_WAV_FILE_CONTENT", "fake.wav")

    oversized = b"RIFF\x00\x00\x00\x00WAVE" + b"\x00" * MAX_FILE_SIZE_BYTES
    with pytest.raises(AudioValidationError, match="exceeds"):
        validate_upload_bytes(oversized, "big.wav")


def test_reject_too_short_or_corrupt_audio():
    short_wav = _make_wav_bytes(dur=0.02)
    with temporary_audio_file(short_wav, ".wav") as tmp_path:
        with pytest.raises(AudioValidationError, match="too short"):
            inspect_audio_file(tmp_path, "short.wav", len(short_wav))

    corrupt_wav = b"RIFF\x24\x00\x00\x00WAVEfmt_corrupted_bytes"
    with temporary_audio_file(corrupt_wav, ".wav") as tmp_path:
        with pytest.raises(AudioValidationError):
            inspect_audio_file(tmp_path, "corrupt.wav", len(corrupt_wav))

    # Pure silence should also be rejected
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(np.zeros(16000, dtype=np.int16).tobytes())
    silent_wav = buf.getvalue()
    with temporary_audio_file(silent_wav, ".wav") as tmp_path:
        with pytest.raises(AudioValidationError, match="silence"):
            inspect_audio_file(tmp_path, "silent.wav", len(silent_wav))


def test_real_checkpoint_inference():
    model_path = ROOT / "models" / "best_model.pt"
    assert model_path.exists()
    bundle = load_bundle(str(model_path))

    wav_bytes = _make_wav_bytes(freq=220.0, dur=2.0)
    with temporary_audio_file(wav_bytes, ".wav") as tmp_path:
        feat = audio_path_to_feature(tmp_path, bundle.audio_cfg, bundle.feat_cfg)
        res = predict_array(bundle, feat)

    assert res["label"] in (0, 1)
    assert res["p_genuine"] + res["p_deepfake"] == pytest.approx(1.0, abs=1e-5)
    assert res["confidence"] == pytest.approx(max(res["p_genuine"], res["p_deepfake"]), abs=1e-6)

    # Multi-segment sliding-window inference (> 4.0s)
    sr = 16000
    t = np.linspace(0, 7.0, sr * 7, endpoint=False)
    y_long = (0.3 * np.sin(2 * np.pi * 220.0 * t)).astype(np.float32)
    seg_res = predict_waveform_segments(bundle, y_long)
    assert seg_res["segment_count"] >= 2
    assert len(seg_res["segment_probs"]) == seg_res["segment_count"]
    assert seg_res["p_genuine"] + seg_res["p_deepfake"] == pytest.approx(1.0, abs=1e-5)
    assert seg_res["representative_feat"].shape[0] == bundle.feat_cfg.n_mels


def test_sqlite_history_crud(tmp_path):
    db_path = tmp_path / "history.db"
    init_db(db_path)

    id1 = add_entry(
        db_path,
        filename="sample1.wav",
        file_size_kb=48.2,
        duration_sec=2.5,
        prediction="REAL",
        confidence=0.94,
        real_probability=0.94,
        fake_probability=0.06,
        inference_ms=120.5,
    )
    id2 = add_entry(
        db_path,
        filename="sample2.wav",
        file_size_kb=64.0,
        duration_sec=3.1,
        prediction="FAKE",
        confidence=0.88,
        real_probability=0.12,
        fake_probability=0.88,
        inference_ms=110.2,
    )

    rows = list_entries(db_path)
    assert [r["id"] for r in rows] == [id2, id1]
    assert rows[0]["prediction"] == "FAKE"

    stats = get_summary_stats(db_path)
    assert stats["total"] == 2
    assert stats["real_count"] == 1
    assert stats["fake_count"] == 1
    assert stats["avg_confidence"] == pytest.approx(0.91, abs=1e-4)

    delete_entry(db_path, id2)
    rows = list_entries(db_path)
    assert len(rows) == 1 and rows[0]["id"] == id1

    clear_entries(db_path)
    assert list_entries(db_path) == []


def test_theme_css_builds_cleanly():
    from app.components import _build_css

    light_css = _build_css("light")
    amoled_css = _build_css("amoled")
    assert "#F2F3F6" in light_css
    assert "#000000" in amoled_css
    assert "[data-testid=\"stAlertContainer\"]" in amoled_css


def test_study_guide_pdf_bytes_valid():
    from app.study_pages import build_study_guide_pdf_bytes

    pdf_bytes = build_study_guide_pdf_bytes()
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 50_000


def test_acoustic_lab_synthesizer_and_inference():
    import torch
    from app.pages_extra import _synthesize_test_wave, _waveform_to_wav_bytes
    from src.predict import load_bundle, predict_waveform_segments

    y = _synthesize_test_wave("Harmonic Formant Sweep", 4.0, sr=16000)
    wav_bytes = _waveform_to_wav_bytes(y, 16000)
    safe_name, suffix = validate_upload_bytes(wav_bytes, "lab_synth.wav")
    assert suffix == ".wav"

    with temporary_audio_file(wav_bytes, suffix) as tmp_path:
        meta, y_dec, sr_dec = inspect_audio_file(tmp_path, safe_name, len(wav_bytes))
    assert meta.duration_sec == pytest.approx(4.0, abs=0.05)

    bundle = load_bundle(str(ROOT / "models" / "best_model.pt"), device=torch.device("cpu"))
    res = predict_waveform_segments(bundle, y_dec, orig_sr=sr_dec)
    assert res["label_name"] in ("Genuine", "Deepfake")
    assert res["segment_count"] >= 1


def test_ten_sample_ai_voices_predict_deepfake():
    import librosa
    import torch
    from src.predict import load_bundle, predict_waveform_segments

    sample_dir = ROOT / "samples" / "ai_voices"
    wavs = sorted(sample_dir.glob("*.wav"))
    assert len(wavs) == 10

    bundle = load_bundle(str(ROOT / "models" / "best_model.pt"), device=torch.device("cpu"))
    for wav in wavs:
        y, sr = librosa.load(str(wav), sr=None, mono=True)
        res = predict_waveform_segments(bundle, y, orig_sr=sr)
        assert res["label_name"] == "Deepfake", f"{wav.name} predicted {res['label_name']} ({res['p_deepfake']:.4f})"


def test_mpeg_format_validation():
    # Valid MPEG audio sync & MPEG container pack headers pass
    clean, ext = validate_upload_bytes(b"ID3" + b"\x00" * 32, "clip.mpeg")
    assert ext == ".mpeg"
    clean2, ext2 = validate_upload_bytes(b"\x00\x00\x01\xba" + b"\x00" * 32, "stream.mpeg")
    assert ext2 == ".mpeg"
    # Spoofed .mpeg rejected
    with pytest.raises(AudioValidationError):
        validate_upload_bytes(b"<html>not mpeg</html>", "bad.mpeg")
