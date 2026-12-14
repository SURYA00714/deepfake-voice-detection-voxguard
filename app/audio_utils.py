"""
Secure audio upload validation and temporary-file handling.

Never trusts file extensions alone: inspects magic-byte signatures and decodes
audio metadata/waveform before passing a temporary file to the inference model.
"""
from __future__ import annotations

import os
import re
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Tuple

import numpy as np

MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024  # 15 MB
MIN_DURATION_SEC = 0.1
MAX_DURATION_SEC = 120.0
ALLOWED_EXTENSIONS = {".wav", ".flac", ".mp3", ".mpeg", ".ogg", ".m4a", ".aac"}


class AudioValidationError(ValueError):
    """Raised when an uploaded file fails security or audio-format checks."""


@dataclass(frozen=True)
class AudioMetadata:
    filename: str
    size_bytes: int
    duration_sec: float
    sample_rate: int
    channels: int


def sanitize_filename(name: str) -> str:
    """Strip directory components and unsafe characters from a filename."""
    base = Path(name or "audio.wav").name
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return cleaned[:120] or "audio.wav"


def _check_magic_bytes(header: bytes, ext: str) -> bool:
    """Verify common audio container signatures so disguised files are rejected."""
    if len(header) < 12:
        return False
    if ext == ".wav":
        return header[:4] == b"RIFF" and header[8:12] == b"WAVE"
    if ext == ".flac":
        return header[:4] == b"fLaC"
    if ext == ".ogg":
        return header[:4] == b"OggS"
    if ext in (".mp3", ".mpeg"):
        # ID3 tag, MPEG audio frame sync (0xFF 0xE0+), or MPEG container pack header
        return (
            header[:3] == b"ID3"
            or (header[0] == 0xFF and (header[1] & 0xE0) == 0xE0)
            or header[:4] in (b"\x00\x00\x01\xba", b"\x00\x00\x01\xb3")
        )
    if ext == ".m4a":
        return header[4:8] == b"ftyp"
    if ext == ".aac":
        # ADTS syncword 0xFFF or M4A container
        return (header[0] == 0xFF and (header[1] & 0xF0) == 0xF0) or header[4:8] == b"ftyp"
    return False


def validate_upload_bytes(data: bytes, filename: str) -> Tuple[str, str]:
    """Validate extension, size, and magic-byte header of uploaded bytes."""
    clean_name = sanitize_filename(filename)
    ext = Path(clean_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise AudioValidationError(
            f"Unsupported file format '{ext or 'unknown'}'. "
            f"Supported formats: {', '.join(sorted(e.lstrip('.').upper() for e in ALLOWED_EXTENSIONS))}."
        )

    if not data:
        raise AudioValidationError("The uploaded file is empty (0 bytes).")

    if len(data) > MAX_FILE_SIZE_BYTES:
        mb = len(data) / (1024 * 1024)
        raise AudioValidationError(
            f"File size ({mb:.1f} MB) exceeds the {MAX_FILE_SIZE_BYTES // (1024 * 1024)} MB limit."
        )

    if not _check_magic_bytes(data[:16], ext):
        raise AudioValidationError(
            f"File content does not match a valid {ext.lstrip('.').upper()} audio header."
        )

    return clean_name, ext


@contextmanager
def temporary_audio_file(data: bytes, suffix: str) -> Iterator[str]:
    """Write bytes to a private temp file and guarantee deletion on exit."""
    fd, tmp_path = tempfile.mkstemp(suffix=suffix, prefix="dfvd_")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        yield tmp_path
    finally:
        try:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
        except OSError:
            pass


def inspect_audio_file(path: str, filename: str, size_bytes: int) -> Tuple[AudioMetadata, np.ndarray, int]:
    """Decode audio metadata and mono waveform for duration/integrity validation."""
    import librosa
    import soundfile as sf

    duration = 0.0
    sr = 16000
    channels = 1

    try:
        info = sf.info(path)
        duration = float(info.duration)
        sr = int(info.samplerate)
        channels = int(info.channels)
    except Exception:
        # Fallback for compressed containers (m4a/aac/mp3) when libsndfile lacks codec
        pass

    try:
        y, loaded_sr = librosa.load(path, sr=None, mono=True)
    except Exception as exc:
        import subprocess

        fd_wav, tmp_wav = tempfile.mkstemp(suffix=".wav", prefix="dfvd_ff_")
        os.close(fd_wav)
        try:
            proc = subprocess.run(
                ["ffmpeg", "-y", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "wav", tmp_wav],
                capture_output=True,
                check=False,
            )
            if proc.returncode != 0:
                raise AudioValidationError(f"Could not decode audio stream: {exc}") from exc
            y, loaded_sr = sf.read(tmp_wav, dtype="float32")
        except AudioValidationError:
            raise
        except Exception as ff_exc:
            raise AudioValidationError(f"Could not decode audio stream: {ff_exc}") from ff_exc
        finally:
            if os.path.exists(tmp_wav):
                try:
                    os.unlink(tmp_wav)
                except OSError:
                    pass

    y = np.asarray(y, dtype=np.float32)
    if y.size == 0:
        raise AudioValidationError("Decoded audio contains no samples.")

    if duration <= 0.0:
        sr = int(loaded_sr)
        duration = float(y.size / max(sr, 1))

    if duration < MIN_DURATION_SEC:
        raise AudioValidationError(
            f"Audio clip is too short ({duration:.2f}s). Minimum duration is {MIN_DURATION_SEC:.1f}s."
        )
    if duration > MAX_DURATION_SEC:
        raise AudioValidationError(
            f"Audio clip is too long ({duration:.1f}s). Maximum duration is {MAX_DURATION_SEC:.0f}s."
        )

    if not np.isfinite(y).all():
        raise AudioValidationError("Audio contains invalid (NaN/Inf) samples.")

    if float(np.max(np.abs(y))) < 1e-6:
        raise AudioValidationError(
            "Audio contains only silence. Please upload or record audible speech."
        )

    meta = AudioMetadata(
        filename=filename,
        size_bytes=size_bytes,
        duration_sec=duration,
        sample_rate=sr,
        channels=channels,
    )
    return meta, y, int(loaded_sr)
