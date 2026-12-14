"""
VoxGuard AI — Dual-Theme Design System (Conicorn Light Studio & True AMOLED Black)
with Monochrome Platinum/Titanium accents (zero blue/cyan neon slop) and full
Streamlit widget styling parity across all pages.
"""
from __future__ import annotations

import streamlit as st


def _build_css(theme_mode: str) -> str:
    is_amoled = theme_mode == "amoled"
    bg_canvas = "#000000" if is_amoled else "#F2F3F6"
    bg_surface = "#0A0A0D" if is_amoled else "#FFFFFF"
    bg_elevated = "#131318" if is_amoled else "#F8F9FB"
    ink_primary = "#F5F5F7" if is_amoled else "#111318"
    ink_secondary = "#A1A1AA" if is_amoled else "#525866"
    ink_muted = "#71717A" if is_amoled else "#8B92A2"
    border_hairline = "rgba(255, 255, 255, 0.12)" if is_amoled else "rgba(17, 19, 24, 0.09)"
    border_strong = "rgba(255, 255, 255, 0.26)" if is_amoled else "rgba(17, 19, 24, 0.20)"

    # Monochrome Platinum (AMOLED) / Obsidian (Light) primary button & accent
    primary_btn_bg = "#F5F5F7" if is_amoled else "#111318"
    primary_btn_fg = "#000000" if is_amoled else "#FFFFFF"
    primary_btn_hover = "#E4E4E7" if is_amoled else "#27272A"
    accent_bar = "#E4E4E7" if is_amoled else "#111318"
    dropzone_border = "rgba(255, 255, 255, 0.24)" if is_amoled else "rgba(17, 19, 24, 0.22)"

    real_bg = "rgba(16, 185, 129, 0.14)" if is_amoled else "#ECFDF5"
    real_fg = "#6EE7B7" if is_amoled else "#065F46"
    fake_bg = "rgba(239, 68, 68, 0.15)" if is_amoled else "#FEF2F2"
    fake_fg = "#FCA5A5" if is_amoled else "#991B1B"
    alert_bg = "#0E0E12" if is_amoled else "#FFFFFF"
    table_head_bg = "#131318" if is_amoled else "#F4F5F7"

    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

:root {{
    --bg-canvas: {bg_canvas};
    --bg-surface: {bg_surface};
    --bg-elevated: {bg_elevated};
    --ink-primary: {ink_primary};
    --ink-secondary: {ink_secondary};
    --ink-muted: {ink_muted};
    --border-hairline: {border_hairline};
    --border-strong: {border_strong};
    --status-warn: #F59E0B;
}}

/* Strip Streamlit default chrome */
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
#MainMenu,
footer {{
    display: none !important;
    visibility: hidden !important;
}}

html, body, [class*="css"], .stApp, [data-testid="stAppViewContainer"] {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--ink-primary) !important;
    background-color: var(--bg-canvas) !important;
    overflow-x: hidden !important;
}}

/* Top Brand + Theme bar and unified single-row Menu Bar */
.st-key-vg_topbar {{
    padding: 0.2rem 0 0.55rem 0;
    align-items: center !important;
    flex-wrap: nowrap !important;
}}
.st-key-vg_left_group {{
    align-items: center !important;
    justify-content: flex-start !important;
    flex-wrap: nowrap !important;
    width: auto !important;
    flex: 1 1 auto !important;
    gap: 0.65rem !important;
}}
.st-key-vg_top_actions {{
    align-items: center !important;
    justify-content: flex-end !important;
    width: auto !important;
    flex: 0 0 auto !important;
}}
[data-testid="stPopover"] > div > button,
[data-testid="stPopover"] button {{
    background-color: var(--bg-surface) !important;
    color: var(--ink-primary) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: 9999px !important;
    font-weight: 600 !important;
    font-size: 0.86rem !important;
    padding: 0 0.95rem !important;
    min-height: 40px !important;
    height: 40px !important;
    white-space: nowrap !important;
    transition: background-color 0.16s ease, border-color 0.16s ease !important;
}}
[data-testid="stPopover"] button:hover {{
    background-color: var(--bg-elevated) !important;
    border-color: var(--ink-primary) !important;
}}
[data-testid="stPopoverBody"] {{
    background-color: var(--bg-surface) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: 16px !important;
    padding: 0.85rem !important;
    min-width: 255px !important;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.22) !important;
}}
[data-testid="stPopoverBody"] [data-testid="stPageLink-NavLink"] {{
    display: flex !important;
    align-items: center !important;
    justify-content: flex-start !important;
    padding: 0.48rem 0.8rem !important;
    border-radius: 10px !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
    color: var(--ink-primary) !important;
    text-decoration: none !important;
    transition: background-color 0.14s ease !important;
}}
[data-testid="stPopoverBody"] [data-testid="stPageLink-NavLink"]:hover {{
    background-color: var(--bg-elevated) !important;
}}
[data-testid="stPopoverBody"] [data-testid="stPageLink-NavLink"][aria-current="page"] {{
    background-color: {primary_btn_bg} !important;
    color: {primary_btn_fg} !important;
    font-weight: 600 !important;
}}
[data-testid="stPopoverBody"] [data-testid="stPageLink-NavLink"][aria-current="page"] p,
[data-testid="stPopoverBody"] [data-testid="stPageLink-NavLink"][aria-current="page"] span {{
    color: {primary_btn_fg} !important;
}}
.st-key-vg_menubar {{
    background-color: var(--bg-surface) !important;
    border: 1px solid var(--border-hairline) !important;
    border-radius: 14px !important;
    padding: 0.3rem 0.4rem !important;
    overflow-x: auto !important;
    overflow-y: hidden !important;
    scrollbar-width: none !important;
    -ms-overflow-style: none !important;
    -webkit-overflow-scrolling: touch !important;
    margin-bottom: 0.55rem !important;
}}
.st-key-vg_menubar::-webkit-scrollbar,
.st-key-vg_submenu::-webkit-scrollbar {{
    display: none !important;
}}
.st-key-vg_submenu {{
    background-color: var(--bg-elevated) !important;
    border: 1px solid var(--border-hairline) !important;
    border-radius: 12px !important;
    padding: 0.25rem 0.35rem !important;
    overflow-x: auto !important;
    overflow-y: hidden !important;
    scrollbar-width: none !important;
    -ms-overflow-style: none !important;
    -webkit-overflow-scrolling: touch !important;
    margin: 0.35rem 0 1rem 0 !important;
}}
.st-key-vg_menubar [data-testid="stPageLink"],
.st-key-vg_submenu [data-testid="stPageLink"] {{
    flex: 0 0 auto !important;
    width: auto !important;
}}
.st-key-vg_menubar [data-testid="stPageLink-NavLink"],
.st-key-vg_submenu [data-testid="stPageLink-NavLink"] {{
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    white-space: nowrap !important;
    border-radius: 9999px !important;
    padding: 0.42rem 0.9rem !important;
    font-size: 0.84rem !important;
    font-weight: 500 !important;
    color: var(--ink-secondary) !important;
    background: transparent !important;
    border: 1px solid transparent !important;
    text-decoration: none !important;
    min-height: 36px !important;
    transition: background-color 0.16s ease, color 0.16s ease, border-color 0.16s ease !important;
}}
.st-key-vg_menubar [data-testid="stPageLink-NavLink"]:hover,
.st-key-vg_submenu [data-testid="stPageLink-NavLink"]:hover {{
    color: var(--ink-primary) !important;
    background-color: var(--bg-elevated) !important;
    border-color: var(--border-hairline) !important;
}}
.st-key-vg_menubar [data-testid="stPageLink-NavLink"][aria-current="page"],
.st-key-vg_submenu [data-testid="stPageLink-NavLink"][aria-current="page"] {{
    background-color: {primary_btn_bg} !important;
    color: {primary_btn_fg} !important;
    border-color: {primary_btn_bg} !important;
    font-weight: 600 !important;
}}
.st-key-vg_menubar [data-testid="stPageLink-NavLink"][aria-current="page"] p,
.st-key-vg_menubar [data-testid="stPageLink-NavLink"][aria-current="page"] span,
.st-key-vg_submenu [data-testid="stPageLink-NavLink"][aria-current="page"] p,
.st-key-vg_submenu [data-testid="stPageLink-NavLink"][aria-current="page"] span {{
    color: {primary_btn_fg} !important;
}}

/* Mobile responsive refinements */
@media (max-width: 768px) {{
    [data-testid="stHorizontalBlock"] {{
        flex-wrap: wrap !important;
        gap: 0.55rem !important;
    }}
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
        flex: 1 1 100% !important;
        min-width: 100% !important;
        width: 100% !important;
    }}
    .st-key-vg_topbar,
    .st-key-vg_left_group,
    .st-key-vg_top_actions,
    .st-key-vg_submenu {{
        flex-wrap: nowrap !important;
        gap: 0.4rem !important;
    }}
    .st-key-vg_topbar {{
        justify-content: space-between !important;
    }}
    .nav-sub {{
        display: none !important;
    }}
    .nav-name {{
        font-size: 0.95rem !important;
    }}
    .nav-mark {{
        width: 32px !important;
        height: 32px !important;
        font-size: 0.85rem !important;
    }}
    [data-testid="stPopover"] button {{
        padding: 0 0.7rem !important;
        font-size: 0.8rem !important;
        min-height: 36px !important;
        height: 36px !important;
    }}
    [data-testid="stTable"],
    .stDataFrame {{
        overflow-x: auto !important;
        -webkit-overflow-scrolling: touch !important;
    }}
    .st-key-vg_menubar [data-testid="stPageLink-NavLink"],
    .st-key-vg_submenu [data-testid="stPageLink-NavLink"] {{
        padding: 0.36rem 0.78rem !important;
        font-size: 0.8rem !important;
        min-height: 34px !important;
    }}
    .stButton > button, .stDownloadButton > button {{
        padding: 0 0.85rem !important;
        font-size: 0.82rem !important;
        min-height: 40px !important;
        height: 40px !important;
    }}
    .block-container,
    [data-testid="stAppViewBlockContainer"],
    [data-testid="stMainBlockContainer"] {{
        padding-left: 0.85rem !important;
        padding-right: 0.85rem !important;
    }}
}}

.block-container,
[data-testid="stAppViewBlockContainer"],
[data-testid="stMainBlockContainer"] {{
    max-width: 1180px;
    padding-top: 0.35rem !important;
    padding-bottom: 4rem !important;
}}

[data-testid="stHorizontalBlock"] {{
    align-items: center !important;
}}

h1, h2, h3, h4, .display-font {{
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif !important;
    letter-spacing: -0.03em;
    color: var(--ink-primary) !important;
}}

p, label, li, td, th,
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {{
    color: var(--ink-primary);
}}

[data-testid="stCaptionContainer"] p {{
    color: var(--ink-secondary) !important;
}}

code, .mono {{
    font-family: 'JetBrains Mono', monospace !important;
    background-color: var(--bg-elevated) !important;
    color: var(--ink-primary) !important;
}}

/* Full-bleed inline 3D Hero stage container */
[data-testid="stHtml"] {{
    overflow: visible !important;
    width: 100% !important;
}}

/* Unified Pill Button System (44px touch targets, zero line wrapping) */
.stButton > button, .stDownloadButton > button {{
    min-height: 44px !important;
    height: 44px !important;
    padding: 0 1.2rem !important;
    border-radius: 9999px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.84rem !important;
    white-space: nowrap !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    transition: all 0.18s cubic-bezier(0.16, 1, 0.3, 1) !important;
}}

.stButton > button[kind="primary"] {{
    background-color: {primary_btn_bg} !important;
    color: {primary_btn_fg} !important;
    border: 1px solid {primary_btn_bg} !important;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.18) !important;
}}
.stButton > button[kind="primary"] p,
.stButton > button[kind="primary"] span {{
    color: {primary_btn_fg} !important;
}}
.stButton > button[kind="primary"]:hover {{
    background-color: {primary_btn_hover} !important;
    border-color: {primary_btn_hover} !important;
    transform: translateY(-1px);
}}

.stButton > button[kind="secondary"], .stDownloadButton > button {{
    background-color: var(--bg-surface) !important;
    color: var(--ink-primary) !important;
    border: 1px solid var(--border-hairline) !important;
}}
.stButton > button[kind="secondary"] p,
.stDownloadButton > button p {{
    color: var(--ink-primary) !important;
}}
.stButton > button[kind="secondary"]:hover, .stDownloadButton > button:hover {{
    background-color: var(--bg-elevated) !important;
    border-color: var(--border-strong) !important;
    transform: translateY(-1px);
}}

/* File Uploader & Browse Button */
[data-testid="stFileUploaderDropzone"] {{
    background-color: var(--bg-surface) !important;
    border: 1.5px dashed {dropzone_border} !important;
    border-radius: 16px !important;
    padding: 1.35rem !important;
    color: var(--ink-primary) !important;
}}
[data-testid="stFileUploaderDropzone"] small,
[data-testid="stFileUploaderDropzone"] span {{
    color: var(--ink-secondary) !important;
}}
[data-testid="stFileUploaderDropzone"] button {{
    background-color: var(--bg-elevated) !important;
    color: var(--ink-primary) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: 9999px !important;
}}
[data-testid="stFileUploaderDropzone"]:hover {{
    border-color: {primary_btn_bg} !important;
    background-color: var(--bg-elevated) !important;
}}

/* Audio Input & Player */
[data-testid="stAudioInput"] {{
    background-color: var(--bg-surface) !important;
    border: 1px solid var(--border-hairline) !important;
    border-radius: 16px !important;
    padding: 0.75rem !important;
}}
[data-testid="stAudioInput"] button {{
    background-color: var(--bg-elevated) !important;
    color: var(--ink-primary) !important;
}}

/* Tabs */
[data-testid="stTabs"] [role="tablist"] {{
    border-bottom: 1px solid var(--border-hairline) !important;
    gap: 0.5rem;
}}
[data-testid="stTabs"] button[role="tab"] {{
    color: var(--ink-secondary) !important;
    background: transparent !important;
    border: none !important;
}}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
    color: var(--ink-primary) !important;
    border-bottom: 2px solid {accent_bar} !important;
}}
[data-testid="stTabs"] [data-baseweb="tab-highlight"] {{
    background-color: {accent_bar} !important;
}}

/* Expanders */
[data-testid="stExpander"],
[data-testid="stExpander"] details,
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary:hover,
[data-testid="stExpander"] summary:focus,
[data-testid="stExpanderDetails"] {{
    background-color: var(--bg-surface) !important;
    color: var(--ink-primary) !important;
    border-color: var(--border-hairline) !important;
}}
[data-testid="stExpander"] {{
    border: 1px solid var(--border-hairline) !important;
    border-radius: 14px !important;
    overflow: hidden !important;
}}
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary svg {{
    color: var(--ink-primary) !important;
    fill: var(--ink-primary) !important;
}}

/* Selectbox, Inputs, Dropdown Menus, Radio & Code Blocks */
[data-baseweb="select"] > div,
[data-baseweb="input"],
[data-baseweb="base-input"],
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input {{
    background-color: var(--bg-surface) !important;
    color: var(--ink-primary) !important;
    border-color: var(--border-strong) !important;
    border-radius: 12px !important;
}}
[data-baseweb="select"] span,
[data-baseweb="select"] div,
[data-baseweb="select"] svg {{
    color: var(--ink-primary) !important;
    fill: var(--ink-primary) !important;
}}
[data-baseweb="popover"],
[data-baseweb="menu"],
ul[role="listbox"] {{
    background-color: var(--bg-surface) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: 12px !important;
}}
li[role="option"],
[data-baseweb="menu"] li {{
    background-color: var(--bg-surface) !important;
    color: var(--ink-primary) !important;
}}
li[role="option"]:hover,
li[role="option"][aria-selected="true"],
[data-baseweb="menu"] li:hover {{
    background-color: var(--bg-elevated) !important;
    color: var(--ink-primary) !important;
}}
[data-testid="stRadio"] label,
[data-testid="stRadio"] p,
[data-testid="stCheckbox"] label,
[data-testid="stCheckbox"] p,
[data-testid="stSelectbox"] label p,
[data-testid="stTextInput"] label p,
[data-testid="stSlider"] label p {{
    color: var(--ink-primary) !important;
}}
[data-testid="stFileUploaderFile"],
[data-testid="stFileUploaderFileName"],
[data-testid="stFileUploaderDeleteBtn"] {{
    background-color: var(--bg-surface) !important;
    color: var(--ink-primary) !important;
}}
[data-testid="stCode"],
[data-testid="stCodeBlock"],
[data-testid="stCodeBlock"] pre,
pre {{
    background-color: var(--bg-elevated) !important;
    color: var(--ink-primary) !important;
    border: 1px solid var(--border-hairline) !important;
    border-radius: 12px !important;
}}
[data-testid="stHeader"],
[data-testid="stToolbar"] {{
    background-color: var(--bg-canvas) !important;
    color: var(--ink-primary) !important;
}}

/* Alerts (st.info, st.error, st.warning, st.success) */
[data-testid="stAlert"],
[data-testid="stAlert"] > div,
[data-testid="stAlertContainer"],
div.stAlert > div {{
    background-color: {alert_bg} !important;
    border: 1px solid var(--border-hairline) !important;
    border-radius: 14px !important;
    color: var(--ink-primary) !important;
}}
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlertContainer"] p,
[data-testid="stAlertContainer"] span {{
    color: var(--ink-primary) !important;
}}
[data-testid="stAlert"] svg {{
    fill: var(--ink-secondary) !important;
    color: var(--ink-secondary) !important;
}}

/* Progress Bar */
[data-testid="stProgress"] > div > div > div {{
    background-color: var(--bg-elevated) !important;
}}
[data-testid="stProgress"] > div > div > div > div {{
    background-color: {accent_bar} !important;
}}

/* Metrics & Tables */
[data-testid="stMetric"] {{
    background-color: var(--bg-surface) !important;
    border: 1px solid var(--border-hairline) !important;
    border-radius: 14px !important;
    padding: 0.9rem 1.05rem !important;
}}
[data-testid="stMetricValue"] {{
    color: var(--ink-primary) !important;
}}
[data-testid="stMetricLabel"] p {{
    color: var(--ink-secondary) !important;
}}
[data-testid="stTable"], .stTable, table {{
    background-color: var(--bg-surface) !important;
    color: var(--ink-primary) !important;
    border-color: var(--border-hairline) !important;
    max-width: 100% !important;
    overflow-x: auto !important;
}}
thead tr th {{
    background-color: {table_head_bg} !important;
    color: var(--ink-primary) !important;
    border-bottom: 1px solid var(--border-hairline) !important;
}}
tbody tr td {{
    background-color: var(--bg-surface) !important;
    color: var(--ink-secondary) !important;
    border-bottom: 1px solid var(--border-hairline) !important;
}}

/* Brand Header */
.nav-brand {{
    display: flex;
    align-items: center;
    gap: 0.7rem;
}}
.nav-mark {{
    width: 34px;
    height: 34px;
    border-radius: 9999px;
    background: {primary_btn_bg};
    color: {primary_btn_fg};
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 800;
    font-size: 0.92rem;
}}
.nav-name {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 800;
    font-size: 1.05rem;
    letter-spacing: -0.02em;
    color: var(--ink-primary);
}}
.nav-sub {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    color: var(--ink-secondary);
    letter-spacing: 0.08em;
    text-transform: uppercase;
}}

/* Progressive Stage Stepper */
.stage-banner {{
    background: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    border-radius: 16px;
    padding: 0.85rem 1.15rem;
    margin: 1rem 0 1.2rem 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.65rem;
}}
.stage-chip {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    padding: 0.32rem 0.8rem;
    border-radius: 9999px;
    border: 1px solid var(--border-hairline);
    background: var(--bg-elevated);
    color: var(--ink-secondary) !important;
}}
.stage-chip.unlocked {{
    background: {primary_btn_bg} !important;
    color: {primary_btn_fg} !important;
    border-color: {primary_btn_bg} !important;
    font-weight: 700;
}}

/* Editorial Statement & Grids */
.statement-wrap {{
    text-align: center;
    max-width: 780px;
    margin: 1.4rem auto 1.5rem auto;
    padding: 0 1rem;
}}
.statement-pill {{
    display: inline-block;
    padding: 0.28rem 0.85rem;
    border-radius: 9999px;
    background: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.08em;
    color: var(--ink-secondary);
    text-transform: uppercase;
    margin-bottom: 0.9rem;
}}
.statement-text {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(1.45rem, 2.9vw, 2.15rem);
    font-weight: 600;
    line-height: 1.24;
    letter-spacing: -0.03em;
    color: var(--ink-primary);
}}
.statement-muted {{
    color: var(--ink-muted);
}}

.grid-2 {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 1rem;
    align-items: stretch;
}}
.grid-3 {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1rem;
    align-items: stretch;
}}
.grid-4 {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1rem;
    align-items: stretch;
}}
@media (max-width: 960px) {{
    .grid-4 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    .grid-3 {{ grid-template-columns: 1fr; }}
    .grid-2 {{ grid-template-columns: 1fr; }}
}}
@media (max-width: 600px) {{
    .grid-4 {{ grid-template-columns: 1fr; }}
    .block-container {{ padding-top: 0.35rem !important; padding-left: 0.85rem; padding-right: 0.85rem; }}
}}

.section-header {{
    margin: 1.75rem 0 0.85rem 0;
}}
.section-kicker {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: var(--ink-muted);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.25rem;
}}
.section-title {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.45rem;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--ink-primary);
    margin: 0;
}}

.ed-card {{
    background: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    border-radius: 16px;
    padding: 1.35rem 1.45rem;
    transition: transform 0.2s ease, border-color 0.2s ease;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}}
.ed-card:hover {{
    transform: translateY(-2px);
    border-color: var(--border-strong);
}}
.ed-kicker {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: var(--ink-muted);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 600;
    margin-bottom: 0.4rem;
}}
.ed-title {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.08rem;
    font-weight: 700;
    color: var(--ink-primary);
    margin-bottom: 0.35rem;
}}
.ed-body {{
    font-size: 0.89rem;
    line-height: 1.56;
    color: var(--ink-secondary);
}}
.stat-num {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(1.75rem, 2.8vw, 2.3rem);
    font-weight: 800;
    letter-spacing: -0.03em;
    color: var(--ink-primary);
}}
.stat-num span {{
    color: var(--ink-muted);
    font-weight: 600;
    font-size: 0.92rem;
    margin-left: 0.3rem;
}}

/* Verdict & Studio Cards */
.verdict-card {{
    border-radius: 16px;
    padding: 1.25rem 1.4rem;
    margin: 0.85rem 0 1.2rem 0;
    border: 1px solid;
}}
.verdict-real {{
    background: {real_bg};
    border-color: rgba(16, 185, 129, 0.35);
    color: {real_fg};
}}
.verdict-fake {{
    background: {fake_bg};
    border-color: rgba(239, 68, 68, 0.35);
    color: {fake_fg};
}}
.verdict-label {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.35rem;
    font-weight: 700;
    letter-spacing: -0.02em;
}}
.verdict-sub {{
    font-size: 0.92rem;
    margin-top: 0.25rem;
    opacity: 0.9;
}}
.meta-box {{
    background: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    border-radius: 12px;
    padding: 0.85rem 1.1rem;
    font-size: 0.85rem;
    color: var(--ink-secondary);
    margin-top: 0.5rem;
}}
.disclaimer-box {{
    background: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    border-left: 3px solid var(--status-warn);
    padding: 0.85rem 1.1rem;
    border-radius: 10px;
    color: var(--ink-secondary);
    font-size: 0.85rem;
    margin-top: 0.9rem;
}}
</style>
"""


def inject_global_styles(theme_mode: str = "light") -> None:
    theme_color = "#000000" if theme_mode == "amoled" else "#F2F3F6"
    st.markdown(
        f"""
        <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
        <meta name="theme-color" content="{theme_color}">
        <meta name="apple-mobile-web-app-capable" content="yes">
        """,
        unsafe_allow_html=True,
    )
    st.markdown(_build_css(theme_mode), unsafe_allow_html=True)


def render_loading_screen(theme_mode: str = "light") -> None:
    """Theme-aware pure-CSS initialization screen (zero iframe overhead)."""
    is_amoled = theme_mode == "amoled"
    bg = "#000000" if is_amoled else "#FFFFFF"
    fg = "#F5F5F7" if is_amoled else "#111318"
    sub = "#A1A1AA" if is_amoled else "#525866"
    spin_top = "#F5F5F7" if is_amoled else "#111318"
    border = "rgba(255,255,255,0.12)" if is_amoled else "rgba(17,19,24,0.08)"
    st.markdown(
        f"""
        <div style="
            background: {bg};
            border: 1px solid {border};
            border-radius: 20px;
            padding: 52px 24px;
            text-align: center;
            color: {fg};
            margin: 2rem auto;
            max-width: 540px;
        ">
            <div style="
                width: 42px; height: 42px; margin: 0 auto 16px auto;
                border-radius: 50%;
                border: 2.5px solid {border};
                border-top-color: {spin_top};
                animation: voxSpin 0.8s linear infinite;
            "></div>
            <div style="font-family: monospace; font-size: 11px; color: {sub}; letter-spacing: 0.14em; text-transform: uppercase; font-weight: 700;">
                VOXGUARD STUDIO
            </div>
            <h2 style="margin: 8px 0 6px 0; font-size: 20px; font-weight: 700; color: {fg};">
                Preparing Acoustic Forensics Engine
            </h2>
            <p style="margin: 0 auto; max-width: 380px; font-size: 13px; color: {sub};">
                Loading SpecNetCNN weights and 16 kHz Log-Mel pipeline…
            </p>
            <style>@keyframes voxSpin {{ to {{ transform: rotate(360deg); }} }}</style>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_conicorn_3d_stage(acc_str: str = "92.27%", eer_str: str = "5.53%", theme_mode: str = "light") -> None:
    """
    Theme-aware full-bleed 3D Studio Headphones + Multi-Harmonic Wavelengths stage.
    Uses Monochrome Platinum/Titanium palette in both Conicorn Light & AMOLED Black.
    """
    is_amoled = theme_mode == "amoled"
    stage_bg = (
        "radial-gradient(circle at 50% 42%, #111115 0%, #050507 55%, #000000 100%)"
        if is_amoled
        else "radial-gradient(circle at 50% 44%, #D8DAE0 0%, #C2C6CE 52%, #AEB3BD 100%)"
    )
    fade_end = "#000000" if is_amoled else "#F2F3F6"
    fade_start = "rgba(0, 0, 0, 0)" if is_amoled else "rgba(242, 243, 246, 0)"
    hud_text = "#A1A1AA" if is_amoled else "rgba(17, 19, 24, 0.78)"
    mode_bar_bg = "rgba(12, 12, 16, 0.88)" if is_amoled else "rgba(255, 255, 255, 0.88)"
    mode_bar_border = "rgba(255, 255, 255, 0.16)" if is_amoled else "rgba(17, 19, 24, 0.12)"
    mode_active_bg = "#F5F5F7" if is_amoled else "#111318"
    mode_active_fg = "#000000" if is_amoled else "#FFFFFF"
    mode_idle_fg = "#F5F5F7" if is_amoled else "#111318"
    bar_idle_hex = "0xe4e4e7" if is_amoled else "0x18181b"
    wave_hexes = (
        "[0xf5f5f7, 0xa1a1aa, 0xd4af37, 0x71717a, 0xe4e4e7]"
        if is_amoled
        else "[0x111318, 0x3f3f46, 0x71717a, 0x52525b, 0xa1a1aa]"
    )

    html = f"""
    <style>
      .stage-3d {{
        position: relative;
        width: 100vw;
        max-width: 100vw;
        left: 50%;
        margin-left: -50vw;
        height: 560px;
        border-radius: 0;
        overflow: hidden;
        background: {stage_bg};
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        font-family: 'Inter', system-ui, sans-serif;
      }}
      @media (max-width: 768px) {{
        .stage-3d {{ height: 440px; }}
      }}
      .stage-fade-bottom {{
        position: absolute;
        left: 0; right: 0; bottom: 0;
        height: 105px;
        background: linear-gradient(to bottom, {fade_start} 0%, {fade_end} 100%);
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
        background: rgba(17, 19, 24, 0.62);
        border: 1px solid rgba(255, 255, 255, 0.22);
        color: #F5F5F7;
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
        background: linear-gradient(95deg, #FFFFFF 0%, #E4E4E7 40%, #FDE68A 75%, #D4D4D8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        filter: drop-shadow(0 6px 24px rgba(0, 0, 0, 0.55));
      }}
      .hero-sub {{
        font-size: 15.5px;
        line-height: 1.55;
        color: rgba(245, 245, 247, 0.92);
        text-shadow: 0 2px 16px rgba(0, 0, 0, 0.7);
        max-width: 540px;
        margin: 0 auto;
      }}
      .stage-hud {{
        position: absolute; bottom: 16px; left: 24px; right: 24px; z-index: 3;
        display: flex; justify-content: space-between; align-items: center;
        font-family: monospace; font-size: 11px; color: {hud_text};
        font-weight: 600;
      }}
      @media (max-width: 600px) {{
        .stage-3d {{ height: 440px; }}
        .hero-overlay {{ padding: 0 18px 66px 18px; }}
        .stage-hud {{
          font-size: 10px;
          flex-direction: column;
          gap: 8px;
          bottom: 12px;
          left: 12px;
          right: 12px;
        }}
        .hero-title {{ font-size: 1.95rem; }}
        .hero-sub {{ font-size: 13.5px; }}
      }}
    </style>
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
          <div style="display:inline-flex; gap:6px; background:{mode_bar_bg}; border:1px solid {mode_bar_border}; padding:4px; border-radius:999px;">
            <button class="mode-btn active" data-mode="idle" style="border:none; background:{mode_active_bg}; color:{mode_active_fg}; font-family:monospace; font-size:10.5px; font-weight:700; padding:4px 10px; border-radius:999px; cursor:pointer;">Ambient</button>
            <button class="mode-btn" data-mode="real" style="border:none; background:transparent; color:{mode_idle_fg}; font-family:monospace; font-size:10.5px; font-weight:600; padding:4px 10px; border-radius:999px; cursor:pointer;">Human Voice</button>
            <button class="mode-btn" data-mode="fake" style="border:none; background:transparent; color:{mode_idle_fg}; font-family:monospace; font-size:10.5px; font-weight:600; padding:4px 10px; border-radius:999px; cursor:pointer;">AI Synthesis</button>
          </div>
          <span>{acc_str} ACCURACY · {eer_str} EER · 16 KHZ</span>
        </div>
        <div class="stage-fade-bottom"></div>
      </div>

      <script>
        (function () {{
          function run2DFallback(stage, canvas) {{
            if (!canvas || canvas.dataset.vg2d === '1') return;
            canvas.dataset.vg2d = '1';
            const ctx = canvas.getContext('2d');
            if (!ctx) return;
            let activeMode = 'idle';
            const cfg2d = {{
              idle: {{ speed: 2.2, color: '{mode_idle_fg}' }},
              real: {{ speed: 1.8, color: '#10b981' }},
              fake: {{ speed: 4.5, color: '#ef4444' }}
            }};
            stage.querySelectorAll('.mode-btn').forEach((btn) => {{
              btn.addEventListener('click', () => {{
                stage.querySelectorAll('.mode-btn').forEach((b) => {{
                  b.style.background = 'transparent';
                  b.style.color = '{mode_idle_fg}';
                }});
                btn.style.background = '{mode_active_bg}';
                btn.style.color = '{mode_active_fg}';
                activeMode = btn.dataset.mode || 'idle';
              }});
            }});
            function resize2d() {{
              canvas.width = stage.clientWidth || window.innerWidth || 360;
              canvas.height = stage.clientHeight || 440;
            }}
            resize2d();
            window.addEventListener('resize', resize2d);
            const t0 = performance.now();
            function draw2d(now) {{
              if (!stage.isConnected) return;
              const t = (now - t0) * 0.001;
              const w = canvas.width, h = canvas.height;
              const c = cfg2d[activeMode];
              ctx.clearRect(0, 0, w, h);
              for (let l = 0; l < 4; l++) {{
                ctx.beginPath();
                ctx.strokeStyle = c.color;
                ctx.globalAlpha = 0.48 - l * 0.1;
                ctx.lineWidth = 1.6;
                for (let x = 0; x <= w; x += 6) {{
                  const nx = (x / w - 0.5) * 8;
                  const env = Math.exp(-Math.abs(nx) * 0.25);
                  const y = h * 0.56 + Math.sin(nx * (1.8 + l * 0.5) - t * (c.speed + l * 0.6)) * (36 * env + 8);
                  if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
                }}
                ctx.stroke();
              }}
              ctx.globalAlpha = 1;
              requestAnimationFrame(draw2d);
            }}
            requestAnimationFrame(draw2d);
          }}

          function bootStage() {{
          const stage = document.getElementById('stage-3d');
          const canvas = document.getElementById('gl-canvas');
          if (!stage || !canvas || canvas.dataset.vgInit === '1') return;
          if (!window.THREE) {{ run2DFallback(stage, canvas); return; }}
          canvas.dataset.vgInit = '1';

          let renderer, scene, camera, animId = null;
          try {{
            renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' }});
          }} catch (e) {{ run2DFallback(stage, canvas); return; }}

          const w = stage.clientWidth || window.innerWidth || 360;
          const h = stage.clientHeight || 440;
          const isMobile = (window.innerWidth || w) < 640;
          renderer.setPixelRatio(isMobile ? 1.0 : Math.min(window.devicePixelRatio || 1, 1.5));
          renderer.setSize(w, h, false);
          renderer.toneMapping = THREE.ACESFilmicToneMapping;
          renderer.toneMappingExposure = {1.35 if is_amoled else 1.2};

          scene = new THREE.Scene();
          camera = new THREE.PerspectiveCamera(38, w / h, 0.1, 100);
          camera.position.set(0, 0.15, isMobile ? 7.8 : 6.4);

          let pmrem = null, envTex = null, envRT = null;
          try {{
            const envSize = 64;
            const envData = new Uint8Array(envSize * envSize * 4);
            for (let y = 0; y < envSize; y++) {{
              for (let x = 0; x < envSize; x++) {{
                const u = x / envSize, v = y / envSize;
                const softboxTop = Math.exp(-Math.pow((v - 0.82) * 4.5, 2)) * 245;
                const rimLeft = Math.exp(-Math.pow((u - 0.18) * 5.0, 2)) * 175;
                const rimRight = Math.exp(-Math.pow((u - 0.84) * 5.0, 2)) * 165;
                const base = 58 + softboxTop * 0.65;
                const idx = (y * envSize + x) * 4;
                envData[idx]     = Math.min(255, base + rimRight * 0.55);
                envData[idx + 1] = Math.min(255, base + rimLeft * 0.45 + rimRight * 0.45);
                envData[idx + 2] = Math.min(255, base + rimLeft * 0.45);
                envData[idx + 3] = 255;
              }}
            }}
            envTex = new THREE.DataTexture(envData, envSize, envSize, THREE.RGBAFormat);
            envTex.mapping = THREE.EquirectangularReflectionMapping;
            envTex.needsUpdate = true;
            pmrem = new THREE.PMREMGenerator(renderer);
            envRT = pmrem.fromEquirectangular(envTex);
            scene.environment = envRT.texture;
          }} catch (_) {{}}

          scene.add(new THREE.AmbientLight(0xffffff, 0.5));
          const keyLight = new THREE.DirectionalLight(0xffffff, 2.3);
          keyLight.position.set(4.5, 6.5, 5.5);
          scene.add(keyLight);
          const rimLightL = new THREE.DirectionalLight(0xf5f5f7, {2.0 if is_amoled else 1.5});
          rimLightL.position.set(-5.5, 2.0, 3.5);
          scene.add(rimLightL);
          const rimLightR = new THREE.DirectionalLight(0xfef3c7, {1.7 if is_amoled else 1.3});
          rimLightR.position.set(5.5, -2.5, 3.5);
          scene.add(rimLightR);

          const anodizedMat = new THREE.MeshPhysicalMaterial({{
            color: 0x16181f, metalness: 0.78, roughness: 0.24,
            clearcoat: 0.85, clearcoatRoughness: 0.12, envMapIntensity: 1.45
          }});
          const titaniumMat = new THREE.MeshStandardMaterial({{
            color: 0xb4b8c4, metalness: 0.94, roughness: 0.16, envMapIntensity: 1.55
          }});
          const leatherMat = new THREE.MeshStandardMaterial({{
            color: 0x1e2028, metalness: 0.08, roughness: 0.72, envMapIntensity: 0.8
          }});
          const grilleMat = new THREE.MeshStandardMaterial({{
            color: 0x0d0f14, metalness: 0.55, roughness: 0.45
          }});

          const hpGroup = new THREE.Group();
          const disposables = [envTex, envRT, anodizedMat, titaniumMat, leatherMat, grilleMat];

          const bandPts = [];
          for (let i = 0; i <= 36; i++) {{
            const a = Math.PI * (i / 36);
            bandPts.push(new THREE.Vector3(Math.cos(a) * 1.48, Math.sin(a) * 1.45 + 0.22, 0));
          }}
          const outerBandGeo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(bandPts), 56, 0.11, 18, false);
          const innerPadPts = bandPts.slice(6, 31).map((p) => new THREE.Vector3(p.x * 0.95, p.y - 0.05, 0));
          const innerPadGeo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(innerPadPts), 36, 0.125, 16, false);
          disposables.push(outerBandGeo, innerPadGeo);
          hpGroup.add(new THREE.Mesh(outerBandGeo, anodizedMat));
          hpGroup.add(new THREE.Mesh(innerPadGeo, leatherMat));

          const cupProfile = [
            new THREE.Vector2(0.0,  0.00), new THREE.Vector2(0.58, 0.00),
            new THREE.Vector2(0.66, 0.06), new THREE.Vector2(0.66, 0.20),
            new THREE.Vector2(0.54, 0.30), new THREE.Vector2(0.28, 0.34),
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
            const slider = new THREE.Mesh(sliderGeo, titaniumMat);
            slider.position.set(side * 1.48, -0.02, 0);
            hpGroup.add(slider);

            const hinge = new THREE.Mesh(hingeGeo, titaniumMat);
            hinge.position.set(side * 1.48, -0.26, 0);
            hinge.rotation.z = Math.PI / 2;
            hpGroup.add(hinge);

            const cupAsm = new THREE.Group();
            cupAsm.position.set(side * 1.38, -0.32, 0);
            cupAsm.rotation.z = side * -0.14;

            const shell = new THREE.Mesh(cupGeo, anodizedMat);
            shell.rotation.z = side * -Math.PI / 2;
            cupAsm.add(shell);

            const trim = new THREE.Mesh(trimGeo, titaniumMat);
            trim.rotation.y = Math.PI / 2;
            trim.position.x = side * 0.22;
            cupAsm.add(trim);

            const cushion = new THREE.Mesh(cushionGeo, leatherMat);
            cushion.rotation.y = Math.PI / 2;
            cushion.position.x = side * -0.11;
            cupAsm.add(cushion);

            const grille = new THREE.Mesh(innerGrilleGeo, grilleMat);
            grille.rotation.y = side * -Math.PI / 2;
            grille.position.x = side * -0.02;
            cupAsm.add(grille);

            hpGroup.add(cupAsm);
          }});

          hpGroup.scale.set(isMobile ? 0.96 : 1.24, isMobile ? 0.96 : 1.24, isMobile ? 0.96 : 1.24);
          scene.add(hpGroup);

          const barCount = isMobile ? 42 : 72;
          const barGeo = new THREE.BoxGeometry(0.055, 1.0, 0.055);
          const barMat = new THREE.MeshStandardMaterial({{
            color: {bar_idle_hex}, metalness: 0.72, roughness: 0.22,
            transparent: true, opacity: 0.55
          }});
          const instBars = new THREE.InstancedMesh(barGeo, barMat, barCount);
          const dummy = new THREE.Object3D();
          scene.add(instBars);
          disposables.push(barGeo, barMat);

          const waveLines = [];
          const wavePts = isMobile ? 96 : 160;
          const waveColors = {wave_hexes};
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
              color: waveColors[wi], transparent: true, opacity: 0.8 - wi * 0.12
            }});
            scene.add(new THREE.Line(wGeo, wMat));
            waveLines.push({{ wGeo, wMat, idx: wi }});
            disposables.push(wGeo, wMat);
          }});

          let tx = 0, ty = 0, activeMode = 'idle';
          const modeCfg = {{
            idle: {{ speed: 2.8, amp: 0.95, barMul: 1.75, barColor: {bar_idle_hex} }},
            real: {{ speed: 2.1, amp: 1.15, barMul: 2.05, barColor: 0x10b981 }},
            fake: {{ speed: 5.2, amp: 0.72, barMul: 1.35, barColor: 0xef4444 }}
          }};
          document.querySelectorAll('.mode-btn').forEach((btn) => {{
            btn.addEventListener('click', () => {{
              document.querySelectorAll('.mode-btn').forEach((b) => {{
                b.style.background = 'transparent';
                b.style.color = '{mode_idle_fg}';
              }});
              btn.style.background = '{mode_active_bg}';
              btn.style.color = '{mode_active_fg}';
              activeMode = btn.dataset.mode;
              barMat.color.setHex(modeCfg[activeMode].barColor);
            }});
          }});
          function updateTilt(clientX, clientY) {{
            const r = stage.getBoundingClientRect();
            if (!r.width || !r.height) return;
            tx = ((clientX - r.left) / r.width - 0.5) * 0.68;
            ty = ((clientY - r.top) / r.height - 0.5) * 0.42;
          }}
          stage.addEventListener('pointermove', (e) => updateTilt(e.clientX, e.clientY));
          stage.addEventListener('touchmove', (e) => {{
            if (e.touches && e.touches[0]) updateTilt(e.touches[0].clientX, e.touches[0].clientY);
          }}, {{ passive: true }});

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
            if (!stage.isConnected || document.hidden) {{ animId = null; return; }}
            animId = requestAnimationFrame(animate);
            renderFrame(clock.getElapsedTime());
          }}
          if (reducedMotion) renderFrame(0.4); else animate();

          document.addEventListener('visibilitychange', () => {{
            if (!document.hidden && stage.isConnected && !animId && !reducedMotion) animate();
          }});

          function onResize() {{
            const nw = stage.clientWidth || window.innerWidth || 360;
            const nh = stage.clientHeight || 440;
            camera.aspect = nw / nh;
            camera.updateProjectionMatrix();
            renderer.setSize(nw, nh, false);
          }}
          if (window.ResizeObserver) {{
            new ResizeObserver(onResize).observe(stage);
          }}
          window.addEventListener('resize', onResize);
          window.addEventListener('beforeunload', () => {{
            if (animId) cancelAnimationFrame(animId);
            window.removeEventListener('resize', onResize);
            disposables.forEach((d) => d && d.dispose && d.dispose());
            if (pmrem) pmrem.dispose();
            renderer.dispose();
          }});
          }}
          if (window.THREE) {{
            bootStage();
          }} else {{
            const s = document.createElement('script');
            s.src = 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js';
            s.async = true;
            s.onload = bootStage;
            s.onerror = function () {{
              const stg = document.getElementById('stage-3d');
              const cvs = document.getElementById('gl-canvas');
              run2DFallback(stg, cvs);
            }};
            document.head.appendChild(s);
          }}
        }})();
      </script>
    """
    st.html(html, unsafe_allow_javascript=True)
