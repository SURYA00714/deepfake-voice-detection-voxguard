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

.block-container,
[data-testid="stAppViewBlockContainer"],
[data-testid="stMainBlockContainer"] {
    max-width: 1180px;
    padding-top: 0.35rem !important;
    padding-bottom: 4rem !important;
}

/* Make the 3D Hero iframe span full-bleed edge-to-edge with zero vertical gap */
iframe[title="streamlit_components_v1.html_v1"],
.stHtml > iframe,
[data-testid="stIFrame"] {
    width: 100vw !important;
    max-width: 100vw !important;
    height: 620px !important;
    min-height: 520px !important;
    margin-left: calc(-50vw + 50%) !important;
    margin-top: -0.65rem !important;
    margin-bottom: -1.25rem !important;
    display: block !important;
}
@media (max-width: 600px) {
    iframe[title="streamlit_components_v1.html_v1"],
    .stHtml > iframe,
    [data-testid="stIFrame"] {
        height: 430px !important;
        min-height: 400px !important;
    }
}

/* Styled Dropzone & File Uploader */
[data-testid="stFileUploaderDropzone"] {
    background-color: #FFFFFF !important;
    border: 1.5px dashed rgba(17, 19, 24, 0.22) !important;
    border-radius: 16px !important;
    padding: 1.35rem !important;
    transition: border-color 0.2s ease, background-color 0.2s ease !important;
}
[data-testid="stFileUploaderDropzone"]:hover {
    border-color: #111318 !important;
    background-color: #F8F9FB !important;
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
    margin: 1.35rem auto 1.6rem auto;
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
    margin: 1.65rem 0 0.85rem 0;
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
        height: 620px;
        border-radius: 0;
        overflow: hidden;
        background: radial-gradient(circle at 50% 44%, #D8DAE0 0%, #C2C6CE 52%, #AEB3BD 100%);
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
      }}
      .stage-fade-bottom {{
        position: absolute;
        left: 0; right: 0; bottom: 0;
        height: 110px;
        background: linear-gradient(to bottom, rgba(242, 243, 246, 0) 0%, #F2F3F6 100%);
        z-index: 2;
        pointer-events: none;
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
        <div class="stage-hud" style="pointer-events:auto;">
          <div style="display:inline-flex; gap:6px; background:rgba(255,255,255,0.88); border:1px solid rgba(17,19,24,0.12); padding:4px; border-radius:999px;">
            <button class="mode-btn active" data-mode="idle" style="border:none; background:#111318; color:#FFF; font-family:monospace; font-size:10.5px; font-weight:700; padding:4px 10px; border-radius:999px; cursor:pointer;">Ambient</button>
            <button class="mode-btn" data-mode="real" style="border:none; background:transparent; color:#111318; font-family:monospace; font-size:10.5px; font-weight:600; padding:4px 10px; border-radius:999px; cursor:pointer;">Human Voice</button>
            <button class="mode-btn" data-mode="fake" style="border:none; background:transparent; color:#111318; font-family:monospace; font-size:10.5px; font-weight:600; padding:4px 10px; border-radius:999px; cursor:pointer;">AI Synthesis</button>
          </div>
          <span>{acc_str} ACCURACY · {eer_str} EER · 16 KHZ</span>
        </div>
        <div class="stage-fade-bottom"></div>
      </div>

      <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
      <script>
        (function () {{
          const stage = document.getElementById('stage-3d');
          const canvas = document.getElementById('gl-canvas');
          if (!window.THREE || !canvas) return;

          let renderer, scene, camera, animId = null, isVisible = true;
          try {{
            renderer = new THREE.WebGLRenderer({{
              canvas,
              antialias: true,
              alpha: true,
              powerPreference: 'high-performance'
            }});
          }} catch (e) {{ return; }}

          const w = stage.clientWidth || 1280;
          const h = stage.clientHeight || 620;
          renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
          renderer.setSize(w, h, false);
          renderer.toneMapping = THREE.ACESFilmicToneMapping;
          renderer.toneMappingExposure = 1.2;

          scene = new THREE.Scene();
          camera = new THREE.PerspectiveCamera(38, w / h, 0.1, 100);
          camera.position.set(0, 0.15, 6.4);

          // Procedural Studio Softbox Environment Map (1 draw-free DataTexture for realistic PBR reflections)
          const envSize = 64;
          const envData = new Uint8Array(envSize * envSize * 4);
          for (let y = 0; y < envSize; y++) {{
            for (let x = 0; x < envSize; x++) {{
              const u = x / envSize, v = y / envSize;
              const softboxTop = Math.exp(-Math.pow((v - 0.82) * 4.5, 2)) * 245;
              const rimLeft = Math.exp(-Math.pow((u - 0.18) * 5.0, 2)) * 180;
              const rimRight = Math.exp(-Math.pow((u - 0.84) * 5.0, 2)) * 165;
              const base = 55 + softboxTop * 0.65;
              const idx = (y * envSize + x) * 4;
              envData[idx]     = Math.min(255, base + rimRight * 0.45);
              envData[idx + 1] = Math.min(255, base + rimLeft * 0.35 + rimRight * 0.35);
              envData[idx + 2] = Math.min(255, base + rimLeft * 0.6);
              envData[idx + 3] = 255;
            }}
          }}
          const envTex = new THREE.DataTexture(envData, envSize, envSize, THREE.RGBAFormat);
          envTex.mapping = THREE.EquirectangularReflectionMapping;
          envTex.needsUpdate = true;
          const pmrem = new THREE.PMREMGenerator(renderer);
          const envRT = pmrem.fromEquirectangular(envTex);
          scene.environment = envRT.texture;

          // Studio Key / Rim / Fill Lighting
          scene.add(new THREE.AmbientLight(0xffffff, 0.45));
          const keyLight = new THREE.DirectionalLight(0xffffff, 2.2);
          keyLight.position.set(4.5, 6.5, 5.5);
          scene.add(keyLight);
          const rimLightL = new THREE.DirectionalLight(0xc7d2fe, 1.8);
          rimLightL.position.set(-5.5, 2.0, 3.5);
          scene.add(rimLightL);
          const rimLightR = new THREE.DirectionalLight(0xfef3c7, 1.5);
          rimLightR.position.set(5.5, -2.5, 3.5);
          scene.add(rimLightR);

          // PBR Materials
          const anodizedMat = new THREE.MeshPhysicalMaterial({{
            color: 0x16181f,
            metalness: 0.78,
            roughness: 0.24,
            clearcoat: 0.85,
            clearcoatRoughness: 0.12,
            envMapIntensity: 1.4
          }});
          const titaniumMat = new THREE.MeshStandardMaterial({{
            color: 0xa1a8b8,
            metalness: 0.94,
            roughness: 0.18,
            envMapIntensity: 1.5
          }});
          const leatherMat = new THREE.MeshStandardMaterial({{
            color: 0x1e2028,
            metalness: 0.08,
            roughness: 0.72,
            envMapIntensity: 0.8
          }});
          const grilleMat = new THREE.MeshStandardMaterial({{
            color: 0x0d0f14,
            metalness: 0.55,
            roughness: 0.45
          }});

          const hpGroup = new THREE.Group();
          const disposables = [envTex, envRT, anodizedMat, titaniumMat, leatherMat, grilleMat];

          // 1. Ergonomic Contoured Headband (connects cleanly at x = ±1.48, y = 0.22)
          const bandPts = [];
          for (let i = 0; i <= 36; i++) {{
            const a = Math.PI * (i / 36);
            bandPts.push(new THREE.Vector3(Math.cos(a) * 1.48, Math.sin(a) * 1.45 + 0.22, 0));
          }}
          const bandCurve = new THREE.CatmullRomCurve3(bandPts);
          const outerBandGeo = new THREE.TubeGeometry(bandCurve, 56, 0.11, 18, false);
          const innerPadPts = bandPts.slice(6, 31).map((p) => new THREE.Vector3(p.x * 0.95, p.y - 0.05, 0));
          const innerPadGeo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(innerPadPts), 36, 0.125, 16, false);
          disposables.push(outerBandGeo, innerPadGeo);
          hpGroup.add(new THREE.Mesh(outerBandGeo, anodizedMat));
          hpGroup.add(new THREE.Mesh(innerPadGeo, leatherMat));

          // 2. Sculpted Lathe Earcup Profile (Outer Dome -> Inner Flat Face)
          const cupProfile = [
            new THREE.Vector2(0.0,  0.00),
            new THREE.Vector2(0.58, 0.00),
            new THREE.Vector2(0.66, 0.06),
            new THREE.Vector2(0.66, 0.20),
            new THREE.Vector2(0.54, 0.30),
            new THREE.Vector2(0.28, 0.34),
            new THREE.Vector2(0.0,  0.34),
          ];
          const cupGeo = new THREE.LatheGeometry(cupProfile, 44);
          const cushionGeo = new THREE.TorusGeometry(0.52, 0.17, 24, 52);
          const trimGeo = new THREE.TorusGeometry(0.56, 0.022, 12, 48);
          const sliderGeo = new THREE.CylinderGeometry(0.052, 0.052, 0.56, 18);
          const hingeGeo = new THREE.CylinderGeometry(0.08, 0.08, 0.18, 20);
          const innerGrilleGeo = new THREE.CircleGeometry(0.42, 36);
          disposables.push(cupGeo, cushionGeo, trimGeo, sliderGeo, hingeGeo, innerGrilleGeo);

          [-1, 1].forEach((side) => {{
            // Telescopic Titanium Slider connecting Headband (y=0.22) to Cup Pivot (y=-0.26)
            const slider = new THREE.Mesh(sliderGeo, titaniumMat);
            slider.position.set(side * 1.48, -0.02, 0);
            hpGroup.add(slider);

            // Anodized Pivot Hinge Collar
            const hinge = new THREE.Mesh(hingeGeo, titaniumMat);
            hinge.position.set(side * 1.48, -0.26, 0);
            hinge.rotation.z = Math.PI / 2;
            hpGroup.add(hinge);

            // Anatomically Angled Earcup Assembly (tilted slightly inward toward head)
            const cupAsm = new THREE.Group();
            cupAsm.position.set(side * 1.38, -0.32, 0);
            cupAsm.rotation.z = side * -0.14;

            // Outer Dome Shell (faces outward: +side * X)
            const shell = new THREE.Mesh(cupGeo, anodizedMat);
            shell.rotation.z = side * -Math.PI / 2;
            cupAsm.add(shell);

            // Brushed Titanium Outer Trim Ring
            const trim = new THREE.Mesh(trimGeo, titaniumMat);
            trim.rotation.y = Math.PI / 2;
            trim.position.x = side * 0.22;
            cupAsm.add(trim);

            // Memory-Foam Ear Cushion (faces inward: -side * X)
            const cushion = new THREE.Mesh(cushionGeo, leatherMat);
            cushion.rotation.y = Math.PI / 2;
            cushion.position.x = side * -0.11;
            cupAsm.add(cushion);

            // Recessed Acoustic Driver Mesh
            const grille = new THREE.Mesh(innerGrilleGeo, grilleMat);
            grille.rotation.y = side * -Math.PI / 2;
            grille.position.x = side * -0.02;
            cupAsm.add(grille);

            hpGroup.add(cupAsm);
          }});

          hpGroup.scale.set(1.26, 1.26, 1.26);
          scene.add(hpGroup);

          // 3. InstancedMesh Frequency Spectrum Bars (Single GPU Draw Call, Sleek Tapered)
          const barCount = 72;
          const barGeo = new THREE.BoxGeometry(0.055, 1.0, 0.055);
          const barMat = new THREE.MeshStandardMaterial({{
            color: 0x1e293b,
            metalness: 0.72,
            roughness: 0.22,
            transparent: true,
            opacity: 0.52
          }});
          const instBars = new THREE.InstancedMesh(barGeo, barMat, barCount);
          const dummy = new THREE.Object3D();
          scene.add(instBars);
          disposables.push(barGeo, barMat);

          // 4. Multi-Harmonic Acoustic Wavelength Ribbons (5 layered harmonic interference strands)
          const waveLines = [];
          const wavePts = 160;
          const waveColors = [0x0f172a, 0x2563eb, 0x0891b2, 0x475569, 0x6366f1];
          [0, 1, 2, 3, 4].forEach((wi) => {{
            const wGeo = new THREE.BufferGeometry();
            const wPos = new Float32Array(wavePts * 3);
            for (let i = 0; i < wavePts; i++) {{
              wPos[i * 3] = ((i / (wavePts - 1)) - 0.5) * 13.6;
              wPos[i * 3 + 1] = -0.18;
              wPos[i * 3 + 2] = -0.65 - wi * 0.26;
            }}
            wGeo.setAttribute('position', new THREE.BufferAttribute(wPos, 3));
            const wMat = new THREE.LineBasicMaterial({{
              color: waveColors[wi],
              transparent: true,
              opacity: 0.78 - wi * 0.12
            }});
            const line = new THREE.Line(wGeo, wMat);
            scene.add(line);
            waveLines.push({{ wGeo, wMat, idx: wi }});
            disposables.push(wGeo, wMat);
          }});

          let tx = 0, ty = 0, activeMode = 'idle';
          const modeCfg = {{
            idle: {{ speed: 2.8, amp: 0.95, barMul: 1.75, barColor: 0x1e293b }},
            real: {{ speed: 2.1, amp: 1.15, barMul: 2.05, barColor: 0x059669 }},
            fake: {{ speed: 5.2, amp: 0.72, barMul: 1.35, barColor: 0xdc2626 }}
          }};
          document.querySelectorAll('.mode-btn').forEach((btn) => {{
            btn.addEventListener('click', () => {{
              document.querySelectorAll('.mode-btn').forEach((b) => {{
                b.style.background = 'transparent';
                b.style.color = '#111318';
              }});
              btn.style.background = '#111318';
              btn.style.color = '#FFFFFF';
              activeMode = btn.dataset.mode;
              barMat.color.setHex(modeCfg[activeMode].barColor);
            }});
          }});
          stage.addEventListener('pointermove', (e) => {{
            const r = stage.getBoundingClientRect();
            tx = ((e.clientX - r.left) / r.width - 0.5) * 0.68;
            ty = ((e.clientY - r.top) / r.height - 0.5) * 0.42;
          }});

          const reducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
          const clock = new THREE.Clock();

          function renderFrame(t) {{
            const cfg = modeCfg[activeMode];
            hpGroup.rotation.y = Math.sin(t * 0.42) * 0.28 + tx;
            hpGroup.rotation.x = Math.cos(t * 0.34) * 0.08 + ty;
            hpGroup.position.y = Math.sin(t * 1.05) * 0.06;

            waveLines.forEach(({{ wGeo, idx }}) => {{
              const pos = wGeo.attributes.position;
              for (let i = 0; i < wavePts; i++) {{
                const x = pos.array[i * 3];
                const env = Math.exp(-Math.abs(x) * 0.14);
                const carrier = Math.sin(x * (1.6 + idx * 0.55) - t * (cfg.speed + idx * 0.65));
                const mod = Math.cos(x * 0.65 + t * 1.4);
                pos.array[i * 3 + 1] = -0.18 + carrier * mod * (cfg.amp * env + 0.12);
              }}
              pos.needsUpdate = true;
            }});

            for (let b = 0; b < barCount; b++) {{
              const x = ((b / (barCount - 1)) - 0.5) * 12.2;
              const env = Math.exp(-Math.abs(x) * 0.13);
              const s = 0.18 + Math.abs(Math.sin(t * (cfg.speed + 1.0) + b * 0.34) * Math.cos(t * 1.6 - b * 0.22)) * (cfg.barMul * env + 0.22);
              dummy.position.set(x, -1.78 + s * 0.32, -0.95);
              dummy.scale.set(1, s, 1);
              dummy.updateMatrix();
              instBars.setMatrixAt(b, dummy.matrix);
            }}
            instBars.instanceMatrix.needsUpdate = true;

            renderer.render(scene, camera);
          }}

          function animate() {{
            if (!isVisible || document.hidden) {{
              animId = null;
              return;
            }}
            animId = requestAnimationFrame(animate);
            renderFrame(clock.getElapsedTime());
          }}

          if (reducedMotion) {{
            renderFrame(0.4);
          }} else {{
            animate();
          }}

          // Auto-pause when off-screen or tab hidden to save GPU/battery
          const visObs = new IntersectionObserver((entries) => {{
            isVisible = entries[0].isIntersecting;
            if (isVisible && !animId && !reducedMotion) animate();
          }}, {{ threshold: 0.05 }});
          visObs.observe(stage);

          document.addEventListener('visibilitychange', () => {{
            if (!document.hidden && isVisible && !animId && !reducedMotion) animate();
          }});

          function onResize() {{
            const nw = stage.clientWidth || window.innerWidth || 1280;
            const nh = stage.clientHeight || window.innerHeight || 720;
            camera.aspect = nw / nh;
            camera.updateProjectionMatrix();
            renderer.setSize(nw, nh, false);
          }}
          window.addEventListener('resize', onResize);
          window.addEventListener('beforeunload', () => {{
            if (animId) cancelAnimationFrame(animId);
            visObs.disconnect();
            window.removeEventListener('resize', onResize);
            disposables.forEach((d) => d && d.dispose && d.dispose());
            pmrem.dispose();
            renderer.dispose();
          }});
        }})();
      </script>
    </body>
    </html>
    """
    components.html(html, height=620)
