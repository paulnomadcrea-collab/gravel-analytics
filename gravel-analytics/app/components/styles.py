"""
Gravel Coach V2 — Complete CSS stylesheet.

Injected once via st.markdown in the main entry point.
"""
from __future__ import annotations

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --bg:          #f1efeb;
    --bg-alt:      #e8e6e1;
    --bg-card:     #fbfaf8;
    --bg-card-h:   #ffffff;
    --bg-sidebar:  #2a3f34;
    --bg-muted:    #e9e7e2;
    --border:      #e3e0da;
    --border-l:    #cfccc5;
    --text:        #1f2e26;
    --text-2:      #4a5851;
    --text-m:      #8d928d;
    --text-d:      #b3b6b1;
    --primary:     #2d4a3c;
    --primary-h:   #3b5d4c;
    --primary-fg:  #f6f4ef;
    --accent:      #4f8a63;
    --accent-h:    #5f9d74;
    --red:         #b8503f;
    --yellow:      #b89a3c;
    --blue:        #4f7f9c;
    --radius:      22px;
    --radius-sm:   12px;
    --radius-lg:   28px;
    --shadow:      0 1px 2px rgba(31,46,38,0.05), 0 8px 24px rgba(31,46,38,0.06);
    --shadow-lg:   0 18px 40px rgba(31,46,38,0.14);
    --transition:  0.18s ease;
}

/* ═══════════════════ RESET & FONTS ═══════════════════ */
html, body, [class*="st-"] {
    font-family: 'Manrope', -apple-system, BlinkMacSystemFont, sans-serif !important;
}
h1, h2, h3, h4, .font-display {
    font-family: 'Manrope', -apple-system, BlinkMacSystemFont, sans-serif !important;
}
.mono { font-family: 'JetBrains Mono', monospace !important; }

/* ═══════════════════ GLOBAL DARK ═══════════════════ */
.stApp, .main .block-container {
    background: var(--bg) !important;
    color: var(--text) !important;
}
.stApp { background-color: var(--bg) !important; }

/* Hide Streamlit default elements (keep sidebar toggle visible) */
#MainMenu, footer,
div[data-testid="stDecoration"] { display: none !important; }
header[data-testid="stHeader"] {
    background: transparent !important;
    border: none !important;
    height: auto !important;
    min-height: 0 !important;
}
/* Hide the main menu area but keep sidebar expand button */
header[data-testid="stHeader"] [data-testid="stToolbar"] > div:not(:has([data-testid="stExpandSidebarButton"])) {
    display: none !important;
}
/* Style the sidebar expand button to match theme */
[data-testid="stExpandSidebarButton"] {
    color: var(--text-m) !important;
}
[data-testid="stExpandSidebarButton"]:hover {
    color: var(--primary) !important;
}

/* Reduce padding */
.main .block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 2rem !important;
    max-width: 1200px !important;
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--border-l); }

/* ═══════════════════ SIDEBAR ═══════════════════ */
section[data-testid="stSidebar"] {
    background: var(--bg-sidebar) !important;
    border-right: none;
    border-radius: 0 32px 32px 0;
    width: 270px !important;
    min-width: 270px !important;
    box-shadow: var(--shadow-lg);
}
section[data-testid="stSidebar"] * { --text: #f1efe9; --text-2: #c9d3cc; --text-m: #8fa398; --border: #3f5648; --primary: #cfe3d3; --primary-fg: #1f2e26; --primary-h:#ffffff; }
section[data-testid="stSidebar"] > div {
    background: var(--bg-sidebar) !important;
    padding-top: 0.5rem !important;
}

/* Nav links */
section[data-testid="stSidebar"] .stRadio label {
    color: var(--text-2) !important;
    padding: 10px 16px !important;
    border-radius: 8px !important;
    margin-bottom: 2px !important;
    transition: all var(--transition);
    font-size: 0.9rem !important;
}
section[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(255,255,255,0.07) !important;
    color: #ffffff !important;
}
section[data-testid="stSidebar"] .stRadio [data-checked="true"] + label,
section[data-testid="stSidebar"] .stRadio label[data-checked="true"] {
    background: rgba(255,255,255,0.12) !important;
    color: #ffffff !important;
    font-weight: 700 !important;
}
/* Hide radio circles */
section[data-testid="stSidebar"] .stRadio [role="radiogroup"] > div > div:first-child {
    display: none !important;
}

/* Sidebar expanders */
section[data-testid="stSidebar"] .streamlit-expanderHeader {
    font-size: 0.8rem !important;
    color: var(--text-m) !important;
    padding: 8px 0 !important;
}

/* Sidebar buttons */
section[data-testid="stSidebar"] button[kind="secondary"] {
    background: transparent !important;
    border: 1px solid var(--border) !important;
    color: var(--text-2) !important;
    font-size: 0.8rem !important;
    border-radius: 6px !important;
    padding: 4px 12px !important;
}
section[data-testid="stSidebar"] button[kind="secondary"]:hover {
    border-color: var(--primary) !important;
    color: var(--primary) !important;
}

/* ═══════════════════ CARDS ═══════════════════ */
.gc-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 24px;
    margin-bottom: 16px;
}
.gc-card-muted {
    background: var(--bg-muted);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px;
}
.gc-card-hover {
    transition: all var(--transition);
    cursor: pointer;
}
.gc-card-hover:hover {
    border-color: var(--border-l);
    background: var(--bg-card-h);
    box-shadow: var(--shadow);
}

/* ═══════════════════ PAGE HEADER ═══════════════════ */
.gc-page-header {
    margin-bottom: 28px;
}
.gc-kicker {
    font-family: 'Manrope', sans-serif;
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--primary);
    margin-bottom: 4px;
}
.gc-page-title {
    font-family: 'Manrope', sans-serif;
    font-size: 1.75rem;
    font-weight: 800;
    color: var(--text);
    line-height: 1.15;
    margin: 0;
}
.gc-page-subtitle {
    font-size: 0.85rem;
    color: var(--text-m);
    margin-top: 4px;
}

/* ═══════════════════ STAT CARDS ═══════════════════ */
.gc-stat-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 18px 20px;
}
.gc-stat {
    display: flex;
    flex-direction: column;
    gap: 2px;
}
.gc-stat-label {
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--text-m);
}
.gc-stat-row {
    display: flex;
    align-items: baseline;
    gap: 6px;
}
.gc-stat-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.55rem;
    font-weight: 500;
    color: var(--text);
    line-height: 1.2;
}
.gc-stat-unit {
    font-size: 0.7rem;
    color: var(--text-m);
}
.gc-stat-delta {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 500;
}
.gc-delta-up { color: var(--accent); }
.gc-delta-down { color: var(--red); }
.gc-delta-neutral { color: var(--text-m); }

/* ═══════════════════ SECTION TITLE ═══════════════════ */
.gc-section-title {
    font-family: 'Manrope', sans-serif;
    font-size: 0.9rem;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 8px;
}
.gc-section-title .icon {
    font-size: 0.85rem;
    opacity: 0.7;
}

/* ═══════════════════ COACH INSIGHT CARD ═══════════════════ */
.gc-coach-reco {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px 24px;
    margin-bottom: 16px;
    position: relative;
    overflow: hidden;
}
.gc-coach-reco::before {
    content: "";
    position: absolute;
    inset: 0;
    opacity: 0.03;
    background: repeating-radial-gradient(circle at 20% 50%, transparent 0, rgba(45,74,60,0.12) 40px),
                repeating-radial-gradient(circle at 80% 50%, transparent 0, rgba(45,74,60,0.08) 40px);
    pointer-events: none;
}
.gc-coach-reco-title {
    font-family: 'Manrope', sans-serif;
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--primary);
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    gap: 6px;
}
.gc-coach-reco-text {
    color: var(--text-2);
    font-size: 0.88rem;
    line-height: 1.55;
    position: relative;
}

/* ═══════════════════ ACTIVITY ROW ═══════════════════ */
.gc-activity-row {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 20px;
    margin-bottom: 8px;
    transition: all var(--transition);
    cursor: pointer;
}
.gc-activity-row:hover {
    border-color: var(--border-l);
    background: var(--bg-card-h);
}
.gc-activity-title {
    font-family: 'Manrope', sans-serif;
    font-weight: 600;
    font-size: 0.9rem;
    color: var(--text);
    margin-bottom: 2px;
}
.gc-activity-meta {
    font-size: 0.75rem;
    color: var(--text-m);
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
}
.gc-activity-stats {
    display: flex;
    gap: 16px;
    margin-top: 8px;
}
.gc-activity-stat {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
    color: var(--text-2);
}
.gc-activity-stat span {
    color: var(--text-m);
    font-family: 'Manrope', sans-serif;
    font-size: 0.7rem;
}

/* ═══════════════════ TAGS / PILLS ═══════════════════ */
.gc-tag {
    display: inline-flex;
    align-items: center;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.04em;
}
.gc-tag-gravel { background: rgba(45,74,60,0.15); color: #2d4a3c; }
.gc-tag-route { background: rgba(79,127,156,0.15); color: #4f7f9c; }
.gc-tag-indoor { background: rgba(122,98,181,0.15); color: #7a62b5; }
.gc-tag-bikepacking { background: rgba(79,138,99,0.15); color: #4f8a63; }

/* Filter pills */
.gc-pills {
    display: flex;
    gap: 6px;
    margin-bottom: 16px;
    flex-wrap: wrap;
}
.gc-pill {
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 0.78rem;
    font-weight: 500;
    border: 1px solid var(--border);
    background: transparent;
    color: var(--text-2);
    cursor: pointer;
    transition: all var(--transition);
}
.gc-pill:hover {
    border-color: var(--primary);
    color: var(--primary);
}
.gc-pill.active {
    background: var(--primary);
    color: var(--primary-fg);
    border-color: var(--primary);
}

/* ═══════════════════ PROGRESS BAR ═══════════════════ */
.gc-progress-bg {
    background: var(--bg-muted);
    border-radius: 20px;
    height: 8px;
    overflow: hidden;
}
.gc-progress-fill {
    height: 100%;
    border-radius: 20px;
    background: var(--primary);
    transition: width 0.4s ease;
}

/* ═══════════════════ TABS ═══════════════════ */
.stTabs [data-baseweb="tab-list"] {
    gap: 0;
    border-bottom: 1px solid var(--border);
}
.stTabs [data-baseweb="tab"] {
    color: var(--text-m) !important;
    font-size: 0.85rem !important;
    padding: 10px 20px !important;
    border-bottom: 2px solid transparent !important;
}
.stTabs [data-baseweb="tab"][aria-selected="true"] {
    color: var(--primary) !important;
    border-bottom-color: var(--primary) !important;
}
.stTabs [data-baseweb="tab"]:hover {
    color: var(--text) !important;
}

/* ═══════════════════ BUTTONS ═══════════════════ */
.stButton button[kind="primary"],
button[data-testid="stBaseButton-primary"] {
    background: var(--primary) !important;
    color: var(--primary-fg) !important;
    border: none !important;
    font-weight: 600 !important;
    border-radius: 8px !important;
}
.stButton button[kind="primary"]:hover,
button[data-testid="stBaseButton-primary"]:hover {
    background: var(--primary-h) !important;
}
.stButton button[kind="secondary"],
button[data-testid="stBaseButton-secondary"] {
    background: transparent !important;
    border: 1px solid var(--border) !important;
    color: var(--text-2) !important;
    border-radius: 8px !important;
}
.stButton button[kind="secondary"]:hover,
button[data-testid="stBaseButton-secondary"]:hover {
    border-color: var(--primary) !important;
    color: var(--primary) !important;
}

/* ═══════════════════ INPUTS ═══════════════════ */
.stNumberInput input, .stTextInput input, .stSelectbox select,
div[data-baseweb="input"] input, div[data-baseweb="select"] {
    background: var(--bg-muted) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
}
.stNumberInput label, .stTextInput label, .stSelectbox label {
    color: var(--text-m) !important;
    font-size: 0.8rem !important;
}

/* ═══════════════════ METRIC CARDS ═══════════════════ */
[data-testid="stMetric"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    padding: 16px !important;
}
[data-testid="stMetric"] label { color: var(--text-m) !important; }
[data-testid="stMetric"] [data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace !important;
    color: var(--text) !important;
}
[data-testid="stMetric"] [data-testid="stMetricDelta"] {
    font-family: 'JetBrains Mono', monospace !important;
}

/* ═══════════════════ EMPTY STATE ═══════════════════ */
.gc-empty-state {
    text-align: center;
    padding: 48px 24px;
    color: var(--text-m);
}
.gc-empty-state .icon {
    font-size: 2.5rem;
    margin-bottom: 12px;
    opacity: 0.5;
}
.gc-empty-state .title {
    font-family: 'Manrope', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: var(--text-2);
    margin-bottom: 4px;
}
.gc-empty-state .desc {
    font-size: 0.85rem;
    max-width: 400px;
    margin: 0 auto;
    line-height: 1.5;
}

/* ═══════════════════ ZONE BARS ═══════════════════ */
.gc-zone-bar-bg {
    background: var(--bg-muted);
    border-radius: 4px;
    height: 24px;
    overflow: hidden;
    position: relative;
}
.gc-zone-bar-fill {
    height: 100%;
    border-radius: 4px;
    transition: width 0.3s ease;
}
.gc-zone-label {
    font-size: 0.75rem;
    color: var(--text-2);
    font-weight: 500;
}
.gc-zone-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    color: var(--text-m);
}

/* ═══════════════════ SETTINGS PAGE ═══════════════════ */
.gc-settings-section {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 24px;
    margin-bottom: 20px;
}
.gc-settings-title {
    font-family: 'Manrope', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 4px;
}
.gc-settings-desc {
    font-size: 0.8rem;
    color: var(--text-m);
    margin-bottom: 16px;
}

/* ═══════════════════ RESPONSIVE ═══════════════════ */
@media (max-width: 768px) {
    .main .block-container {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }
    .gc-stat-value { font-size: 1.3rem; }
    .gc-page-title { font-size: 1.4rem; }
    .gc-activity-stats { flex-wrap: wrap; gap: 8px; }
}

section[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child:not([data-testid="stMarkdownContainer"]) { display: none !important; }
section[data-testid="stSidebar"] [data-testid="stIconMaterial"] { color: #c9d3cc !important; }
/* les icônes Material gardent leur police (sinon le texte de la ligature s'affiche) */
[data-testid="stIconMaterial"], span[role="img"][translate="no"] { font-family: 'Material Symbols Rounded' !important; }
section[data-testid="stSidebar"] .stRadio label { width: 100%; }
section[data-testid="stSidebar"] .stRadio [role="radiogroup"] { gap: 2px; }
.gc-stat-value { font-family: 'Manrope', sans-serif !important; font-weight: 700; }
/* ═══════════════════ DA « SENTIER » : cartes douces, boutons pilule, onglets à point ═══════════════════ */
.gc-card, .gc-stat-card, .gc-coach-reco, .gc-activity-row, .gc-settings-section {
    border: none !important;
    box-shadow: var(--shadow);
}
.gc-page-title { font-weight: 700; letter-spacing: -0.02em; font-size: 2rem; }
.gc-kicker { color: var(--text-m); letter-spacing: 0.18em; }
.stApp .stButton > button, .stApp .stDownloadButton > button, .stApp [data-testid="stFormSubmitButton"] > button {
    border-radius: 999px !important;
    padding: 0.55rem 1.3rem !important;
    font-weight: 600 !important;
    border: 1px solid var(--border-l) !important;
    transition: all var(--transition);
}
.stApp .stButton > button[kind="primary"], .stApp [data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"] {
    background: var(--primary) !important; color: var(--primary-fg) !important; border-color: var(--primary) !important;
}
.stApp .stButton > button[kind="primary"]:hover { background: var(--primary-h) !important; }
.stApp input, .stApp textarea, .stApp [data-baseweb="select"] > div {
    border-radius: 14px !important;
}
[data-testid="stFileUploaderDropzone"] {
    border-radius: 24px !important; border: 1.5px dashed var(--border-l) !important; background: var(--bg-card) !important;
}
[data-testid="stExpander"] { border-radius: 22px !important; border: none !important; box-shadow: var(--shadow); background: var(--bg-card); overflow: hidden; }
.stTabs [data-baseweb="tab-list"] { gap: 22px; border-bottom: none !important; }
.stTabs [data-baseweb="tab"] { padding: 6px 0 14px 0 !important; position: relative; color: var(--text-d) !important; font-weight: 600; }
.stTabs [aria-selected="true"] { color: var(--text) !important; border-bottom: none !important; }
.stTabs [aria-selected="true"]::after {
    content: ""; position: absolute; left: 50%; bottom: 4px; width: 4px; height: 4px; margin-left: -2px;
    border-radius: 50%; background: var(--text);
}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none !important; }
/* tiroir latéral */
.gc-profile { display:flex; align-items:center; gap:12px; padding: 18px 8px 22px 8px; }
.gc-avatar { width:44px; height:44px; border-radius:50%; background:#cfe3d3; color:#1f2e26; display:flex; align-items:center; justify-content:center; font-weight:800; }
.gc-profile-name { font-weight:700; font-size:0.95rem; color:#ffffff; line-height:1.2; }
.gc-profile-sub { font-size:0.72rem; color:#8fa398; }
.gc-syncchip { display:flex; align-items:center; gap:8px; font-size:0.78rem; color:#c9d3cc; padding:10px 12px; border-radius:16px; background:rgba(255,255,255,0.07); margin: 6px 0 10px 0; }
.gc-dot { width:8px; height:8px; border-radius:50%; background:#7fb391; flex-shrink:0; }
.gc-dot.off { background:#d98a7c; }
/* anneau de progression (hero) */
.gc-ring-wrap { display:flex; align-items:center; gap:24px; flex-wrap:wrap; }
.gc-ring { position:relative; width:168px; height:168px; flex-shrink:0; }
.gc-ring svg { width:168px; height:168px; }
.gc-ring-c { position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; }
.gc-ring-v { font-size:2rem; font-weight:800; color:var(--text); line-height:1; letter-spacing:-0.02em; }
.gc-ring-v small { font-size:0.95rem; font-weight:600; color:var(--text-2); margin-left:2px; }
.gc-ring-l { font-size:0.78rem; color:var(--text-m); margin-top:4px; }
/* cartes de connexion */
.gc-conn { display:flex; align-items:center; gap:14px; }
.gc-conn-ic { width:46px; height:46px; border-radius:16px; background:var(--bg-muted); display:flex; align-items:center; justify-content:center; font-weight:800; color:var(--primary); flex-shrink:0; }
.gc-conn-name { font-weight:700; color:var(--text); }
.gc-conn-sub { font-size:0.8rem; color:var(--text-m); }
.gc-badge { margin-left:auto; border-radius:999px; padding:4px 12px; font-size:0.72rem; font-weight:700; white-space:nowrap; }
.gc-badge.ok { background:rgba(79,138,99,0.15); color:#3d7a53; }
.gc-badge.warn { background:rgba(184,154,60,0.18); color:#8a7228; }
.gc-badge.off { background:var(--bg-muted); color:var(--text-m); }
</style>
"""
