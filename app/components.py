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


def render_conicorn_3d_stage(acc_str: str = "92.27%", eer_str: str = "5.53%") -> None:
    """
    Conicorn-style full-bleed studio stage with a procedural Three.js
    3D Obsidian-Chrome Headphones model + live Frequency Wavelengths
    centered behind the editorial headline. Zero iframe navigation.
    """
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
    <meta charset="utf-8" />
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Plus+Jakarta+Sans:wght@700;800&display=swap');
      html, body {{
        margin: 0; padding: 0; width: 100%; height: 100%;
        overflow: hidden; background: transparent;
        font-family: 'Inter', system-ui, sans-serif;
      }}
      .stage-3d {{
        position: relative;
        width: 100%;
        height: 510px;
        border-radius: 26px;
        overflow: hidden;
        background: radial-gradient(circle at 50% 42%, #D8DAE0 0%, #BFC3CB 55%, #A7ACB6 100%);
        border: 1px solid rgba(17, 19, 24, 0.12);
        box-shadow: 0 24px 60px -15px rgba(17, 19, 24, 0.16);
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
      }}
      #gl-canvas {{
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        z-index: 1;
      }}
      .hero-overlay {{
        position: relative;
        z-index: 2;
        text-align: center;
        padding: 0 24px;
        max-width: 780px;
        pointer-events: none;
      }}
      .hero-pill {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 6px 14px;
        border-radius: 999px;
        background: rgba(17, 19, 24, 0.55);
        border: 1px solid rgba(255, 255, 255, 0.22);
        color: #F8FAFC;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        margin-bottom: 16px;
        backdrop-filter: blur(8px);
      }}
      .hero-title {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: clamp(2.25rem, 5vw, 3.8rem);
        font-weight: 800;
        line-height: 1.05;
        letter-spacing: -0.035em;
        margin: 0 0 14px 0;
        background: linear-gradient(95deg, #FFFFFF 0%, #E0E7FF 35%, #FEF3C7 65%, #BAE6FD 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        filter: drop-shadow(0 6px 24px rgba(17, 19, 24, 0.45));
      }}
      .hero-sub {{
        font-size: 15.5px;
        line-height: 1.55;
        color: rgba(255, 255, 255, 0.94);
        text-shadow: 0 2px 16px rgba(17, 19, 24, 0.65);
        max-width: 540px;
        margin: 0 auto;
      }}
      .stage-hud {{
        position: absolute; bottom: 16px; left: 22px; right: 22px; z-index: 2;
        display: flex; justify-content: space-between; align-items: center;
        font-family: monospace; font-size: 11px; color: rgba(17, 19, 24, 0.78);
        font-weight: 600; pointer-events: none;
      }}
      .hud-tag {{
        background: rgba(255, 255, 255, 0.85);
        border: 1px solid rgba(17, 19, 24, 0.12);
        padding: 5px 12px; border-radius: 999px;
        color: #111318;
      }}
      @media (max-width: 600px) {{
        .stage-3d {{ height: 390px; border-radius: 20px; }}
        .stage-hud {{ font-size: 10px; }}
      }}
    </style>
    </head>
    <body>
      <div class="stage-3d" id="stage-3d">
        <canvas id="gl-canvas"></canvas>
        <div class="hero-overlay">
          <div class="hero-pill">✦ VOXGUARD ACOUSTIC FORENSICS</div>
          <h1 class="hero-title">Intelligent Voice<br/>Authenticity Detection</h1>
          <p class="hero-sub">
            We analyze speech waveforms and 128-bin Log-Mel spectrograms to distinguish genuine human voice from AI synthesis.
          </p>
        </div>
        <div class="stage-hud">
          <span class="hud-tag">● 3D STUDIO HEADPHONES · LIVE WAVELENGTH</span>
          <span>{acc_str} ACCURACY · {eer_str} EER · 16 KHZ</span>
        </div>
      </div>

      <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
      <script>
        (function () {{
          const stage = document.getElementById('stage-3d');
          const canvas = document.getElementById('gl-canvas');
          if (!window.THREE || !canvas) return;

          let renderer, scene, camera, animId;
          try {{
            renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' }});
          }} catch (e) {{ return; }}

          const w = stage.clientWidth || 960;
          const h = stage.clientHeight || 510;
          renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
          renderer.setSize(w, h, false);

          scene = new THREE.Scene();
          camera = new THREE.PerspectiveCamera(42, w / h, 0.1, 100);
          camera.position.set(0, 0.25, 6.1);

          // Studio Lighting for Glossy Obsidian Headphones
          scene.add(new THREE.AmbientLight(0xffffff, 0.85));
          const keyLight = new THREE.DirectionalLight(0xffffff, 2.4);
          keyLight.position.set(4, 6, 5);
          scene.add(keyLight);

          const rimLeft = new THREE.DirectionalLight(0xbae6fd, 1.8);
          rimLeft.position.set(-5, 2, 3);
          scene.add(rimLeft);

          const rimRight = new THREE.PointLight(0xfde68a, 1.4, 18);
          rimRight.position.set(4, -3, 4);
          scene.add(rimRight);

          // Procedural 3D Studio Headphones Group
          const hpGroup = new THREE.Group();
          const shellMat = new THREE.MeshStandardMaterial({{
            color: 0x181b22,
            metalness: 0.82,
            roughness: 0.22,
          }});
          const padMat = new THREE.MeshStandardMaterial({{
            color: 0x262a34,
            metalness: 0.35,
            roughness: 0.65,
          }});
          const accentMat = new THREE.MeshStandardMaterial({{
            color: 0x94a3b8,
            metalness: 0.92,
            roughness: 0.15,
          }});

          // Headband arch
          const bandGeo = new THREE.TorusGeometry(1.48, 0.14, 24, 64, Math.PI * 1.08);
          const band = new THREE.Mesh(bandGeo, shellMat);
          band.rotation.z = -Math.PI * 0.04;
          band.position.y = 0.25;
          hpGroup.add(band);

          // Left & Right Earcups
          const cupGeo = new THREE.CylinderGeometry(0.66, 0.62, 0.42, 40);
          const cushionGeo = new THREE.TorusGeometry(0.56, 0.16, 20, 48);
          const ringGeo = new THREE.TorusGeometry(0.46, 0.03, 12, 40);

          [-1, 1].forEach((side) => {{
            const cup = new THREE.Mesh(cupGeo, shellMat);
            cup.rotation.z = Math.PI / 2;
            cup.position.set(side * 1.52, -0.18, 0);
            hpGroup.add(cup);

            const cushion = new THREE.Mesh(cushionGeo, padMat);
            cushion.rotation.y = Math.PI / 2;
            cushion.position.set(side * 1.30, -0.18, 0);
            hpGroup.add(cushion);

            const trim = new THREE.Mesh(ringGeo, accentMat);
            trim.rotation.y = Math.PI / 2;
            trim.position.set(side * 1.74, -0.18, 0);
            hpGroup.add(trim);
          }});

          hpGroup.scale.set(1.18, 1.18, 1.18);
          scene.add(hpGroup);

          // Frequency Wavelength Lines & Spectrum Bars
          const waveLines = [];
          const wavePts = 140;
          [0, 1, 2].forEach((wi) => {{
            const wGeo = new THREE.BufferGeometry();
            const wPos = new Float32Array(wavePts * 3);
            for (let i = 0; i < wavePts; i++) {{
              wPos[i * 3] = ((i / (wavePts - 1)) - 0.5) * 11.5;
              wPos[i * 3 + 1] = -0.2;
              wPos[i * 3 + 2] = -0.7 - wi * 0.35;
            }}
            wGeo.setAttribute('position', new THREE.BufferAttribute(wPos, 3));
            const wMat = new THREE.LineBasicMaterial({{
              color: wi === 0 ? 0x111318 : (wi === 1 ? 0x334155 : 0x64748b),
              transparent: true,
              opacity: 0.65 - wi * 0.18
            }});
            const line = new THREE.Line(wGeo, wMat);
            scene.add(line);
            waveLines.push({{ line, wGeo, wMat, idx: wi }});
          }});

          // Frequency Spectrum Bars
          const barCount = 44;
          const barGeo = new THREE.BoxGeometry(0.08, 1.0, 0.08);
          const barMat = new THREE.MeshStandardMaterial({{
            color: 0x111318,
            metalness: 0.5,
            roughness: 0.3,
            transparent: true,
            opacity: 0.48
          }});
          const bars = [];
          for (let b = 0; b < barCount; b++) {{
            const mesh = new THREE.Mesh(barGeo, barMat);
            const x = ((b / (barCount - 1)) - 0.5) * 9.8;
            mesh.position.set(x, -1.65, -0.8);
            scene.add(mesh);
            bars.push({{ mesh, x, idx: b }});
          }}

          let tx = 0, ty = 0;
          stage.addEventListener('pointermove', (e) => {{
            const r = stage.getBoundingClientRect();
            tx = ((e.clientX - r.left) / r.width - 0.5) * 0.7;
            ty = ((e.clientY - r.top) / r.height - 0.5) * 0.45;
          }});

          const clock = new THREE.Clock();
          function animate() {{
            animId = requestAnimationFrame(animate);
            const t = clock.getElapsedTime();

            hpGroup.rotation.y = Math.sin(t * 0.45) * 0.28 + tx;
            hpGroup.rotation.x = Math.cos(t * 0.35) * 0.08 + ty;
            hpGroup.position.y = Math.sin(t * 1.1) * 0.08;

            waveLines.forEach(({{ wGeo, idx }}) => {{
              const pos = wGeo.attributes.position;
              for (let i = 0; i < wavePts; i++) {{
                const x = pos.array[i * 3];
                const env = Math.exp(-Math.abs(x) * 0.18);
                const freq = 1.8 + idx * 0.7;
                pos.array[i * 3 + 1] = -0.2 + Math.sin(x * freq - t * (3.2 + idx)) * (0.75 * env + 0.12);
              }}
              pos.needsUpdate = true;
            }});

            bars.forEach(({{ mesh, x, idx }}) => {{
              const env = Math.exp(-Math.abs(x) * 0.15);
              const s = 0.25 + Math.abs(Math.sin(t * 3.8 + idx * 0.42)) * (1.4 * env + 0.25);
              mesh.scale.y = s;
              mesh.position.y = -1.7 + s * 0.35;
            }});

            renderer.render(scene, camera);
          }}
          animate();

          function onResize() {{
            const nw = stage.clientWidth || 960, nh = stage.clientHeight || 510;
            camera.aspect = nw / nh;
            camera.updateProjectionMatrix();
            renderer.setSize(nw, nh, false);
          }}
          window.addEventListener('resize', onResize);
          window.addEventListener('beforeunload', () => {{
            cancelAnimationFrame(animId);
            window.removeEventListener('resize', onResize);
            bandGeo.dispose(); cupGeo.dispose(); cushionGeo.dispose(); ringGeo.dispose();
            shellMat.dispose(); padMat.dispose(); accentMat.dispose();
            barGeo.dispose(); barMat.dispose();
            waveLines.forEach((w) => {{ w.wGeo.dispose(); w.wMat.dispose(); }});
            renderer.dispose();
          }});
        }})();
      </script>
    </body>
    </html>
    """
    components.html(html, height=525)
