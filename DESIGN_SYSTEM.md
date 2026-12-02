# VoxGuard AI — Design System Rules

This document defines the immutable visual, structural, and engineering contract for **VoxGuard AI**, synthesizing the Figma *Voice Design UI Kit* / *AI Voice Assistant Animation* references and `shadcn-admin` dark slate tokens.

---

## 1. Token Definitions

Tokens are defined in [`.streamlit/config.toml`](.streamlit/config.toml) and as CSS custom properties in [`app/components.py`](app/components.py).

```css
:root {
    /* Tier 1 & 2 Surface Tokens (Shadcn Slate-Obsidian) */
    --bg-canvas: #090D16;
    --bg-card: #0F172A;
    --bg-muted: #1E293B;
    --border-subtle: rgba(255, 255, 255, 0.09);
    --border-strong: rgba(255, 255, 255, 0.16);

    /* Typography & Contrast */
    --text-primary: #F8FAFC;
    --text-secondary: #94A3B8;

    /* Semantic Accents */
    --accent-cyan: #06B6D4;
    --accent-cyan-bright: #22D3EE;
    --accent-emerald: #10B981;   /* REAL / Genuine */
    --accent-crimson: #EF4444;   /* FAKE / Deepfake */
    --accent-amber: #F59E0B;     /* Threshold / Disclaimer */
}
```

- **Typography Scale (Major Third `1.250`)**:
  - Display Headings: `Space Grotesk` (`600`, `700`), `-0.025em` to `-0.03em` tracking.
  - Body Copy: `Inter` (`400`, `500`, `600`), `1.6` line-height.
  - Telemetry & Metadata: `JetBrains Mono` (`400`, `500`, `600`).
- **Spacing Rhythm**: 8px incremental scale (`8px`, `16px`, `24px`, `32px`, `48px`, `64px`).

---

## 2. Component Library

UI primitives live in [`app/components.py`](app/components.py) and [`app/streamlit_app.py`](app/streamlit_app.py):

- `inject_global_styles()`: Injects fonts, CSS tokens, mobile-first breakpoints, and PWA meta tags.
- `render_loading_screen()`: Initial session preloader while [`models/best_model.pt`](models/best_model.pt) loads on CPU.
- `render_threejs_hero()`: Stacked-card Three.js 3D Voice Orb with interactive `Waiting` / `Listening` / `Thinking` states and WebGL resource disposal.
- `_render_navbar()`: URL-synced (`?page=`) multi-page navigation bar.
- `_render_results()`: Verdict banner, probability metrics, segment timeline, waveform, and Log-Mel spectrogram.

---

## 3. Frameworks & Libraries

- **UI Framework**: Streamlit (`>=1.30`) with `st.components.v1.html` for WebGL 3D.
- **3D Engine**: Three.js `r128` (pointer-reactive, `requestAnimationFrame`, `beforeunload` GPU disposal).
- **ML & Audio**: PyTorch CPU (`>=2.0`), Librosa (`>=0.10`), SoundFile (`>=0.12`), Matplotlib (`Agg` backend).
- **Persistence**: Session-scoped SQLite (`app/history.py`) — zero cross-user data leakage.

---

## 4. Asset Management

- Trained model weights: [`models/best_model.pt`](models/best_model.pt) (2.3 MB, loaded once via `@st.cache_resource`).
- Benchmark figures: [`reports/figures/`](reports/figures/) (`confusion_matrix.png`, `roc_curve.png`, `training_history.png`).
- User audio uploads: Validated in-memory, processed via `temporary_audio_file()`, and deleted immediately after inference.

---

## 5. Icon System

- Minimalist semantic status indicators (`🛡️`, `✅ REAL`, `⚠️ FAKE`) paired with WCAG AA-compliant contrast pills and micro-borders.

---

## 6. Styling Approach & Mobile Responsiveness

- **Breakpoints**:
  - Desktop (`>= 769px`): 60/40 asymmetric hero, 4-column telemetry grid, side-by-side waveform & spectrogram.
  - Tablet/Mobile (`<= 768px`, `<= 480px`): Stacked single-column layout, `min-height: 44px` touch targets for all buttons, compact 280px 3D stage, and `viewport-fit=cover` PWA meta support.
- **Anti-Slop Policy**: No ungrounded glassmorphism, no random purple/pink gradients, no fake statistics or decorative charts.

---

## 7. Project Structure

```text
├── .streamlit/config.toml   # Dark theme & 15 MB upload cap
├── app/
│   ├── streamlit_app.py     # Multi-page app (?page=home|studio|history|architecture|security)
│   ├── components.py        # Design tokens, mobile CSS, Three.js 3D Voice Orb
│   ├── audio_utils.py       # Magic-byte validation & temp-file cleanup
│   └── history.py           # Session-scoped SQLite CRUD
├── src/
│   ├── predict.py           # SpecNetCNN loading & batched sliding-window inference
│   ├── features.py          # 16 kHz mono resampling & 128-bin Log-Mel extraction
│   └── model.py             # SpecNetCNN architecture
├── models/best_model.pt     # Trained PyTorch checkpoint
├── reports/                 # metrics.json & evaluation figures
└── tests/                   # pytest suite (pipeline + app features)
```
