"""
VoxGuard AI — Conicorn-Inspired Light Editorial Design System & 3D Acoustic Stage.

Cool platinum canvas (#F2F3F6), crisp white elevated cards (#FFFFFF), obsidian
ink (#111318), Plus Jakarta Sans + Inter + JetBrains Mono typography, equal-height
CSS Grid layouts, and a pure Three.js 3D Acoustic Harmonic Field (zero iframe navigation).
"""
from __future__ import annotations

import streamlit as st
import streamlit.components.v1 as components


GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

:root {
    --bg-canvas: #F2F3F6;
    --bg-surface: #FFFFFF;
    --bg-subtle: #E6E8EE;
    --ink-primary: #111318;
    --ink-secondary: #525866;
    --ink-muted: #8B92A2;
    --border-hairline: rgba(17, 19, 24, 0.08);
    --border-strong: rgba(17, 19, 24, 0.16);
    --status-real: #059669;
    --status-real-bg: #ECFDF5;
    --status-fake: #DC2626;
    --status-fake-bg: #FEF2F2;
    --status-warn: #D97706;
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
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--ink-primary);
    background-color: var(--bg-canvas);
}

.stApp {
    background-color: var(--bg-canvas);
}

.block-container {
    max-width: 1180px;
    padding-top: 1.2rem;
    padding-bottom: 4.5rem;
}

[data-testid="stHorizontalBlock"] {
    align-items: center !important;
}

h1, h2, h3, h4, .display-font {
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif !important;
    letter-spacing: -0.03em;
    color: var(--ink-primary);
}

code, .mono {
    font-family: 'JetBrains Mono', monospace !important;
}

/* Unified Pill Button System (44px touch targets, zero line wrapping) */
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
    transition: all 0.18s cubic-bezier(0.16, 1, 0.3, 1) !important;
}

.stButton > button[kind="primary"] {
    background-color: #111318 !important;
    color: #FFFFFF !important;
    border: 1px solid #111318 !important;
    box-shadow: 0 4px 14px rgba(17, 19, 24, 0.16) !important;
}
.stButton > button[kind="primary"]:hover {
    background-color: #252A34 !important;
    border-color: #252A34 !important;
    transform: translateY(-1px);
}

.stButton > button[kind="secondary"], .stDownloadButton > button {
    background-color: #FFFFFF !important;
    color: #111318 !important;
    border: 1px solid var(--border-hairline) !important;
    box-shadow: 0 1px 2px rgba(17, 19, 24, 0.03) !important;
}
.stButton > button[kind="secondary"]:hover, .stDownloadButton > button:hover {
    background-color: #F8F9FB !important;
    border-color: var(--border-strong) !important;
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
    border-radius: 9999px;
    background: #111318;
    color: #FFFFFF;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 800;
    font-size: 0.92rem;
}
.nav-name {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 800;
    font-size: 1.05rem;
    letter-spacing: -0.02em;
    color: var(--ink-primary);
}
.nav-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    color: var(--ink-secondary);
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

/* Editorial Hero Banner */
.hero-kicker {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.32rem 0.85rem;
    border-radius: 9999px;
    background: #FFFFFF;
    border: 1px solid var(--border-hairline);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    color: var(--ink-primary);
    margin-bottom: 1rem;
}
.hero-h1 {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(2.15rem, 4.2vw, 3.35rem);
    font-weight: 800;
    line-height: 1.06;
    letter-spacing: -0.035em;
    color: #111318;
    margin: 0 0 0.9rem 0;
}
.hero-h1 span {
    color: #525866;
}
.hero-lead {
    font-size: 1.03rem;
    line-height: 1.62;
    color: var(--ink-secondary);
    max-width: 660px;
    margin: 0 0 1.4rem 0;
}

/* Editorial Statement */
.statement-wrap {
    text-align: center;
    max-width: 780px;
    margin: 2.5rem auto 2rem auto;
    padding: 0 1rem;
}
.statement-pill {
    display: inline-block;
    padding: 0.28rem 0.85rem;
    border-radius: 9999px;
    background: #FFFFFF;
    border: 1px solid var(--border-hairline);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.08em;
    color: var(--ink-secondary);
    text-transform: uppercase;
    margin-bottom: 0.95rem;
}
.statement-text {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(1.5rem, 3vw, 2.25rem);
    font-weight: 600;
    line-height: 1.24;
    letter-spacing: -0.03em;
    color: #111318;
}
.statement-muted {
    color: #8B92A2;
}

/* Equal-Height CSS Grids */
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

.section-header {
    margin: 2.25rem 0 1rem 0;
}
.section-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: var(--ink-muted);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.25rem;
}
.section-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.45rem;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--ink-primary);
    margin: 0;
}

.ed-card {
    background: #FFFFFF;
    border: 1px solid var(--border-hairline);
    border-radius: 18px;
    padding: 1.4rem 1.5rem;
    box-shadow: 0 1px 2px rgba(17, 19, 24, 0.03), 0 8px 24px -6px rgba(17, 19, 24, 0.05);
    transition: transform 0.2s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.2s ease;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.ed-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 2px 6px rgba(17, 19, 24, 0.04), 0 14px 32px -6px rgba(17, 19, 24, 0.08);
}
.ed-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: var(--ink-muted);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 600;
    margin-bottom: 0.45rem;
}
.ed-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--ink-primary);
    margin-bottom: 0.4rem;
}
.ed-body {
    font-size: 0.9rem;
    line-height: 1.58;
    color: var(--ink-secondary);
}

.stat-num {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(1.8rem, 2.8vw, 2.35rem);
    font-weight: 800;
    letter-spacing: -0.03em;
    color: #111318;
}
.stat-num span {
    color: #8B92A2;
    font-weight: 600;
    font-size: 0.95rem;
    margin-left: 0.3rem;
}

/* Studio Verdict Cards */
.verdict-card {
    border-radius: 16px;
    padding: 1.25rem 1.4rem;
    margin: 0.85rem 0 1.2rem 0;
    border: 1px solid;
}
.verdict-real {
    background: var(--status-real-bg);
    border-color: rgba(5, 150, 105, 0.3);
    color: #065F46;
}
.verdict-fake {
    background: var(--status-fake-bg);
    border-color: rgba(220, 38, 38, 0.3);
    color: #991B1B;
}
.verdict-label {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.35rem;
    font-weight: 700;
    letter-spacing: -0.02em;
}
.verdict-sub {
    font-size: 0.92rem;
    margin-top: 0.25rem;
    opacity: 0.9;
}
.meta-box {
    background: #FFFFFF;
    border: 1px solid var(--border-hairline);
    border-radius: 12px;
    padding: 0.85rem 1.1rem;
    font-size: 0.85rem;
    color: var(--ink-secondary);
    margin-top: 0.5rem;
}
.disclaimer-box {
    background: #FFFFFF;
    border: 1px solid var(--border-hairline);
    border-left: 3px solid var(--status-warn);
    padding: 0.85rem 1.1rem;
    border-radius: 10px;
    color: var(--ink-secondary);
    font-size: 0.85rem;
    margin-top: 0.9rem;
}
</style>
"""


def inject_global_styles() -> None:
    st.markdown(
        """
        <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
        <meta name="theme-color" content="#F2F3F6">
        <meta name="apple-mobile-web-app-capable" content="yes">
        """,
        unsafe_allow_html=True,
    )
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def render_loading_screen() -> None:
    """Minimal Conicorn light-studio initialization screen shown once per session."""
    html = """
    <div style="
        background: radial-gradient(circle at 50% 40%, #FFFFFF 0%, #E7E9EF 100%);
        border: 1px solid rgba(17, 19, 24, 0.08);
        border-radius: 22px;
        padding: 52px 24px;
        text-align: center;
        color: #111318;
        font-family: 'Inter', -apple-system, sans-serif;
        box-shadow: 0 12px 40px rgba(17, 19, 24, 0.06);
    ">
        <div style="
            width: 42px; height: 42px; margin: 0 auto 16px auto;
            border-radius: 50%;
            border: 2.5px solid rgba(17, 19, 24, 0.12);
            border-top-color: #111318;
            animation: spin 0.8s linear infinite;
        "></div>
        <div style="font-family: monospace; font-size: 11px; color: #525866; letter-spacing: 0.14em; text-transform: uppercase; font-weight: 700;">
            VOXGUARD STUDIO
        </div>
        <h2 style="margin: 8px 0 6px 0; font-size: 20px; font-weight: 700; letter-spacing: -0.02em;">
            Preparing Acoustic Forensics Engine
        </h2>
        <p style="margin: 0 auto; max-width: 380px; font-size: 13px; color: #525866;">
            Loading SpecNetCNN weights and 16 kHz Log-Mel pipeline…
        </p>
        <style>@keyframes spin { to { transform: rotate(360deg); } }</style>
    </div>
    """
    components.html(html, height=255)


def render_conicorn_3d_stage() -> None:
    """
    Pure Three.js 3D Acoustic Frequency Field & Harmonic Rings inside a
    Conicorn Light Editorial stage (#FFFFFF -> #E6E8EE). Zero iframe navigation.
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
        height: 390px;
        border-radius: 22px;
        overflow: hidden;
        background: radial-gradient(circle at 50% 44%, #FFFFFF 0%, #ECEEF2 58%, #E1E4EB 100%);
        border: 1px solid rgba(17, 19, 24, 0.08);
        box-shadow: 0 18px 50px -15px rgba(17, 19, 24, 0.08);
      }
      #gl-canvas { width: 100%; height: 100%; display: block; }
      .stage-hud {
        position: absolute; bottom: 14px; left: 18px; right: 18px;
        display: flex; justify-content: space-between; align-items: center;
        font-family: monospace; font-size: 11px; color: #525866;
        pointer-events: none;
      }
      .hud-tag {
        background: rgba(255, 255, 255, 0.92);
        border: 1px solid rgba(17, 19, 24, 0.1);
        padding: 5px 12px; border-radius: 999px;
        color: #111318; font-weight: 600;
      }
      @media (max-width: 600px) {
        .stage-3d { height: 270px; border-radius: 18px; }
        .stage-hud { font-size: 10px; }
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

          const w = stage.clientWidth || 860;
          const h = stage.clientHeight || 390;
          renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
          renderer.setSize(w, h, false);

          scene = new THREE.Scene();
          camera = new THREE.PerspectiveCamera(44, w / h, 0.1, 100);
          camera.position.set(0, 1.85, 5.6);
          camera.lookAt(0, -0.2, 0);

          const cols = 56, rows = 34;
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
          const gridMat = new THREE.PointsMaterial({ color: 0x111318, size: 0.052, transparent: true, opacity: 0.42 });
          const waveGrid = new THREE.Points(gridGeo, gridMat);
          scene.add(waveGrid);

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
            const rMat = new THREE.LineBasicMaterial({ color: 0x111318, transparent: true, opacity: 0.28 - i * 0.07 });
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
            const nw = stage.clientWidth || 860, nh = stage.clientHeight || 390;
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
    components.html(html, height=405)
