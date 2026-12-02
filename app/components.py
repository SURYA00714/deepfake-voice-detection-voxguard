"""
VoxGuard AI — Hear Beyond Reality Design System & 3D Acoustic Canvas.

Applies the exact dark-mode acoustic forensics tokens from
stitch_auravoice_ai_forensics_platform.zip (#080B12 / #151C2B / #273247 / #42D9FF /
#477BFF / #9670FF) with full-width CSS Grid alignment and zero-sandbox-error 3D WebGL.
"""
from __future__ import annotations

from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"


def render_aura_template(template_name: str, height: int = 2200) -> None:
    """Render an exact Stitch AuraVoice HTML template inside Streamlit."""
    tpl_path = TEMPLATES_DIR / template_name
    if not tpl_path.exists():
        st.error(f"Template not found: {template_name}")
        return
    html = tpl_path.read_text(encoding="utf-8")
    # Hide embedded multi-page <header> and broken relative ../mp-* links so
    # Streamlit's native topbar handles all navigation cleanly without sandbox errors.
    override_css = """
    <style>
      header, nav[aria-label*="Mobile"], a[href*="../mp-"] { display: none !important; }
      body { background-color: #080B12 !important; }
    </style>
    """
    html = html.replace("</head>", f"{override_css}\n</head>", 1)
    components.html(html, height=height, scrolling=True)


GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&family=Space+Grotesk:wght@600;700&display=swap');

:root {
    --surface: #080B12;
    --surface-secondary: #101522;
    --surface-card: #151C2B;
    --surface-elevated: #1C2538;
    --on-surface: #F1F5F9;
    --on-surface-muted: #94A3B8;
    --outline: #273247;
    --outline-strong: #384663;
    --primary: #42D9FF;
    --on-primary: #001F27;
    --secondary: #477BFF;
    --tertiary: #9670FF;
    --real: #1F7A53;
    --real-text: #4ADE80;
    --fake: #C93B3B;
    --fake-text: #F87171;
}

/* Strip Streamlit default chrome */
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
#MainMenu,
footer {
    display: none !important;
    visibility: hidden !important;
}

html, body, [class*="css"] {
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
    color: var(--on-surface);
    background-color: var(--surface);
}

.stApp {
    background-color: var(--surface);
}

.block-container {
    max-width: 1320px;
    padding-top: 1.1rem;
    padding-bottom: 4rem;
}

[data-testid="stHorizontalBlock"] {
    align-items: center !important;
}

h1, h2, h3, h4, .display-font {
    font-family: 'Space Grotesk', system-ui, sans-serif !important;
    letter-spacing: -0.025em;
    color: var(--on-surface);
}

code, .mono {
    font-family: 'JetBrains Mono', monospace !important;
}

/* Unified Pill Button System */
.stButton > button, .stDownloadButton > button {
    min-height: 44px !important;
    height: 44px !important;
    padding: 0 1.25rem !important;
    border-radius: 9999px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    white-space: nowrap !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    transition: all 0.18s cubic-bezier(0.22, 1, 0.36, 1) !important;
}

.stButton > button[kind="primary"] {
    background-color: var(--primary) !important;
    color: var(--on-primary) !important;
    border: 1px solid var(--primary) !important;
    box-shadow: 0 4px 16px rgba(66, 217, 255, 0.22) !important;
}
.stButton > button[kind="primary"]:hover {
    background-color: #6EE4FF !important;
    border-color: #6EE4FF !important;
    transform: translateY(-1px);
}

.stButton > button[kind="secondary"], .stDownloadButton > button {
    background-color: var(--surface-card) !important;
    color: var(--on-surface) !important;
    border: 1px solid var(--outline) !important;
}
.stButton > button[kind="secondary"]:hover, .stDownloadButton > button:hover {
    background-color: var(--surface-elevated) !important;
    border-color: var(--outline-strong) !important;
    transform: translateY(-1px);
}

/* Brand Header */
.nav-brand {
    display: flex;
    align-items: center;
    gap: 0.7rem;
}
.nav-mark {
    width: 34px;
    height: 34px;
    border-radius: 10px;
    background: linear-gradient(135deg, rgba(66, 217, 255, 0.18), rgba(71, 123, 255, 0.18));
    border: 1px solid rgba(66, 217, 255, 0.45);
    color: var(--primary);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 0.95rem;
}
.nav-name {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1.05rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--on-surface);
}
.nav-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    color: var(--primary);
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

/* Precision Forensic Cards & Equal-Height Grids */
.grid-2 {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 1rem;
    align-items: stretch;
}
.grid-3 {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1rem;
    align-items: stretch;
}
.grid-4 {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1rem;
    align-items: stretch;
}
@media (max-width: 960px) {
    .grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .grid-3 { grid-template-columns: 1fr; }
    .grid-2 { grid-template-columns: 1fr; }
}
@media (max-width: 600px) {
    .grid-4 { grid-template-columns: 1fr; }
    .block-container { padding-top: 0.75rem; padding-left: 0.85rem; padding-right: 0.85rem; }
}

.ed-card {
    background: var(--surface-card);
    border: 1px solid var(--outline);
    border-radius: 14px;
    padding: 1.35rem 1.45rem;
    transition: border-color 0.2s ease, background-color 0.2s ease, transform 0.2s ease;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.ed-card:hover {
    border-color: var(--outline-strong);
    background: var(--surface-elevated);
    transform: translateY(-2px);
}
.ed-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: var(--primary);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 600;
    margin-bottom: 0.45rem;
}
.ed-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.08rem;
    font-weight: 600;
    color: var(--on-surface);
    margin-bottom: 0.4rem;
}
.ed-body {
    font-size: 0.89rem;
    line-height: 1.58;
    color: var(--on-surface-muted);
}

/* Verdict & Studio Cards */
.verdict-card {
    border-radius: 14px;
    padding: 1.25rem 1.4rem;
    margin: 0.85rem 0 1.2rem 0;
    border: 1px solid;
}
.verdict-real {
    background: rgba(31, 122, 83, 0.14);
    border-color: rgba(74, 222, 128, 0.4);
    color: #F0FDF4;
}
.verdict-fake {
    background: rgba(201, 59, 59, 0.15);
    border-color: rgba(248, 113, 113, 0.4);
    color: #FEF2F2;
}
.verdict-label {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.35rem;
    font-weight: 700;
    letter-spacing: -0.02em;
}
.verdict-sub {
    font-size: 0.92rem;
    margin-top: 0.25rem;
    color: #CBD5E1;
}
.meta-box {
    background: var(--surface-card);
    border: 1px solid var(--outline);
    border-radius: 12px;
    padding: 0.85rem 1.1rem;
    font-size: 0.85rem;
    color: var(--on-surface-muted);
    margin-top: 0.5rem;
}
.disclaimer-box {
    background: var(--surface-secondary);
    border: 1px solid var(--outline);
    border-left: 3px solid var(--primary);
    padding: 0.85rem 1.1rem;
    border-radius: 10px;
    color: #CBD5E1;
    font-size: 0.85rem;
    margin-top: 0.9rem;
}
</style>
"""


def inject_global_styles() -> None:
    st.markdown(
        """
        <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
        <meta name="theme-color" content="#080B12">
        <meta name="apple-mobile-web-app-capable" content="yes">
        """,
        unsafe_allow_html=True,
    )
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def render_loading_screen() -> None:
    """Minimal Hear-Beyond-Reality initialization screen shown once per session."""
    html = """
    <div style="
        background: radial-gradient(circle at 50% 40%, #151C2B 0%, #080B12 85%);
        border: 1px solid #273247;
        border-radius: 16px;
        padding: 52px 24px;
        text-align: center;
        color: #F1F5F9;
        font-family: 'Inter', -apple-system, sans-serif;
    ">
        <div style="
            width: 44px; height: 44px; margin: 0 auto 16px auto;
            border-radius: 50%;
            border: 2.5px solid #273247;
            border-top-color: #42D9FF;
            animation: spin 0.8s linear infinite;
        "></div>
        <div style="font-family: monospace; font-size: 11px; color: #42D9FF; letter-spacing: 0.14em; text-transform: uppercase; font-weight: 700;">
            VOXGUARD · HEAR BEYOND REALITY
        </div>
        <h2 style="margin: 8px 0 6px 0; font-size: 20px; font-weight: 700;">
            Initializing Acoustic Forensics Engine
        </h2>
        <p style="margin: 0 auto; max-width: 390px; font-size: 13px; color: #94A3B8;">
            Loading SpecNetCNN weights and 16 kHz Log-Mel spectrogram pipeline…
        </p>
        <style>@keyframes spin { to { transform: rotate(360deg); } }</style>
    </div>
    """
    components.html(html, height=250)


def render_3d_acoustic_canvas() -> None:
    """
    Pure Three.js Interactive 3D Acoustic Frequency Field & Harmonic Rings
    styled in the Hear Beyond Reality palette (#080B12 / #42D9FF / #477BFF / #9670FF).
    Zero parent-frame navigation calls.
    """
    html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
    <meta charset="utf-8" />
    <style>
      html, body {
        margin: 0; padding: 0; width: 100%; height: 100%;
        overflow: hidden; background: transparent;
        font-family: 'Inter', system-ui, sans-serif;
      }
      .stage-3d {
        position: relative;
        width: 100%;
        height: 410px;
        border-radius: 16px;
        overflow: hidden;
        background: radial-gradient(circle at 50% 42%, #151C2B 0%, #101522 55%, #080B12 100%);
        border: 1px solid #273247;
      }
      #gl-canvas { width: 100%; height: 100%; display: block; }
      .stage-hud {
        position: absolute; bottom: 14px; left: 18px; right: 18px;
        display: flex; justify-content: space-between; align-items: center;
        font-family: monospace; font-size: 11px; color: #94A3B8;
        pointer-events: none;
      }
      .hud-tag {
        background: rgba(8, 11, 18, 0.85); border: 1px solid #273247;
        padding: 4px 12px; border-radius: 999px; color: #42D9FF; font-weight: 600;
      }
      @media (max-width: 600px) {
        .stage-3d { height: 290px; }
      }
    </style>
    </head>
    <body>
      <div class="stage-3d" id="stage-3d">
        <canvas id="gl-canvas"></canvas>
        <div class="stage-hud">
          <span class="hud-tag">● 3D ACOUSTIC HARMONIC FIELD</span>
          <span>16 kHz · 128-BIN LOG-MEL · INTERACTIVE</span>
        </div>
      </div>

      <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
      <script>
        (function () {
          const stage = document.getElementById('stage-3d');
          const canvas = document.getElementById('gl-canvas');
          if (!window.THREE || !canvas) return;

          let renderer, scene, camera, animId;
          try {
            renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
          } catch (e) { return; }

          const w = stage.clientWidth || 880;
          const h = stage.clientHeight || 410;
          renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
          renderer.setSize(w, h, false);

          scene = new THREE.Scene();
          camera = new THREE.PerspectiveCamera(44, w / h, 0.1, 100);
          camera.position.set(0, 1.85, 5.6);
          camera.lookAt(0, -0.2, 0);

          const cols = 58, rows = 36;
          const gridGeo = new THREE.BufferGeometry();
          const posArr = new Float32Array(cols * rows * 3);
          let k = 0;
          for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
              posArr[k * 3] = (c - cols / 2) * 0.24;
              posArr[k * 3 + 1] = -0.65;
              posArr[k * 3 + 2] = (r - rows / 2) * 0.24;
              k++;
            }
          }
          gridGeo.setAttribute('position', new THREE.BufferAttribute(posArr, 3));
          const gridMat = new THREE.PointsMaterial({ color: 0x42D9FF, size: 0.055, transparent: true, opacity: 0.72 });
          const waveGrid = new THREE.Points(gridGeo, gridMat);
          scene.add(waveGrid);

          const ringColors = [0x42D9FF, 0x477BFF, 0x9670FF];
          const rings = [];
          [1.25, 1.85, 2.45].forEach((rad, i) => {
            const pts = 96;
            const rGeo = new THREE.BufferGeometry();
            const rPos = new Float32Array(pts * 3);
            for (let p = 0; p < pts; p++) {
              const a = (p / pts) * Math.PI * 2;
              rPos[p * 3] = Math.cos(a) * rad;
              rPos[p * 3 + 1] = 0.25;
              rPos[p * 3 + 2] = Math.sin(a) * rad;
            }
            rGeo.setAttribute('position', new THREE.BufferAttribute(rPos, 3));
            const rMat = new THREE.LineBasicMaterial({ color: ringColors[i], transparent: true, opacity: 0.55 - i * 0.12 });
            const loop = new THREE.LineLoop(rGeo, rMat);
            scene.add(loop);
            rings.push({ loop, rGeo, rMat, pts, idx: i });
          });

          let tx = 0, ty = 0;
          stage.addEventListener('pointermove', (e) => {
            const r = stage.getBoundingClientRect();
            tx = ((e.clientX - r.left) / r.width - 0.5) * 1.2;
            ty = ((e.clientY - r.top) / r.height - 0.5) * 0.7;
          });

          const clock = new THREE.Clock();
          function animate() {
            animId = requestAnimationFrame(animate);
            const t = clock.getElapsedTime();
            const pos = gridGeo.attributes.position;
            let n = 0;
            for (let r = 0; r < rows; r++) {
              for (let c = 0; c < cols; c++) {
                const x = pos.array[n * 3], z = pos.array[n * 3 + 2];
                const dist = Math.sqrt(x * x + z * z);
                const amp = Math.sin(dist * 1.9 - t * 2.5) * 0.34 + Math.cos(x * 1.3 + t * 1.5) * 0.14;
                pos.array[n * 3 + 1] = -0.65 + amp * Math.exp(-dist * 0.13);
                n++;
              }
            }
            pos.needsUpdate = true;

            rings.forEach(({ loop, rGeo, pts, idx }) => {
              const rp = rGeo.attributes.position;
              for (let p = 0; p < pts; p++) {
                const a = (p / pts) * Math.PI * 2;
                rp.array[p * 3 + 1] = 0.25 + Math.sin(a * (4 + idx * 2) + t * (2.0 + idx * 0.5)) * 0.11;
              }
              rp.needsUpdate = true;
              loop.rotation.y = t * (0.12 - idx * 0.03) + tx * 0.22;
            });

            waveGrid.rotation.y = tx * 0.16;
            waveGrid.rotation.x = ty * 0.10;
            renderer.render(scene, camera);
          }
          animate();

          function onResize() {
            const nw = stage.clientWidth || 880, nh = stage.clientHeight || 410;
            camera.aspect = nw / nh;
            camera.updateProjectionMatrix();
            renderer.setSize(nw, nh, false);
          }
          window.addEventListener('resize', onResize);
          window.addEventListener('beforeunload', () => {
            cancelAnimationFrame(animId);
            window.removeEventListener('resize', onResize);
            gridGeo.dispose(); gridMat.dispose();
            rings.forEach((r) => { r.rGeo.dispose(); r.rMat.dispose(); });
            renderer.dispose();
          });
        })();
      </script>
    </body>
    </html>
    """
    components.html(html, height=425)
