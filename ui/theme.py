"""Oyunun ortak görsel dili: renkler, yazı tipleri, Streamlit öğelerinin oyun stiline
çevrilmesi ve birkaç küçük HTML yardımcısı (sabıka fotoğrafı, damga, yıldız).

Her ekran en başta apply_base_theme() çağırır; ekrana özel stiller kendi dosyalarında durur.
"""
from __future__ import annotations

import base64
import hashlib
import html
import re
from pathlib import Path

import streamlit as st

# ── Renkler ───────────────────────────────────────────────────────────────────
INK = "#0a0c10"
PANEL = "#12161f"
PANEL_2 = "#1a1f2b"
BRASS = "#d4af37"
BRASS_HI = "#f6e05e"
PAPER = "#ece0c2"
PAPER_INK = "#2b2118"
BLOOD = "#c53030"
TEXT = "#e2e8f0"
MUTED = "#a0aec0"

_HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{3,6}$")

_BASE_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800;900&family=Special+Elite&family=Inter:wght@400;500;600;700&display=swap');

/* ── Streamlit kabuğunu gizle: oyun tam ekran görünsün ── */
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"], #MainMenu, footer {{ display: none !important; }}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {{ display: none !important; }}
.block-container {{ padding-top: 1.4rem !important; padding-bottom: 3rem !important; max-width: 1320px; }}

/* ── Zemin: vinyet ve hafif sis ── */
.stApp {{
    background:
        radial-gradient(ellipse at 50% -10%, rgba(212,175,55,0.10) 0%, rgba(0,0,0,0) 55%),
        radial-gradient(ellipse at 50% 120%, rgba(0,0,0,0.9) 0%, rgba(0,0,0,0) 60%),
        {INK};
    color: {TEXT};
    font-family: 'Inter', sans-serif;
}}
::-webkit-scrollbar {{ width: 10px; }}
::-webkit-scrollbar-thumb {{ background: #2a3040; border-radius: 6px; }}

/* ── Butonlar ── */
.stButton > button, .stFormSubmitButton > button {{
    background: linear-gradient(180deg, #1d2330 0%, #151a24 100%);
    color: {TEXT};
    border: 1px solid rgba(212,175,55,0.35);
    border-radius: 8px;
    font-weight: 600;
    letter-spacing: 0.4px;
    transition: transform .12s ease, border-color .12s ease, box-shadow .12s ease;
}}
.stButton > button:hover, .stFormSubmitButton > button:hover {{
    border-color: {BRASS};
    color: {BRASS_HI};
    transform: translateY(-1px);
    box-shadow: 0 6px 16px rgba(0,0,0,0.45);
}}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {{
    background: linear-gradient(180deg, #e2c35a 0%, {BRASS} 45%, #a98622 100%);
    color: #14100a;
    border: 1px solid {BRASS_HI};
    letter-spacing: 1px;
    font-weight: 800;
    box-shadow: 0 4px 18px rgba(212,175,55,0.28);
}}
.stButton > button[kind="primary"]:hover {{ color: #000; box-shadow: 0 6px 22px rgba(212,175,55,0.45); }}
.stButton > button:disabled {{ opacity: 0.45; transform: none; }}

/* ── Giriş kutuları ── */
.stTextInput input, .stSelectbox div[data-baseweb="select"] > div {{
    background: #0f131b !important;
    border: 1px solid rgba(212,175,55,0.28) !important;
    color: {TEXT} !important;
    border-radius: 8px !important;
}}
.stTextInput input:focus {{ border-color: {BRASS} !important; box-shadow: 0 0 0 1px {BRASS} !important; }}
.stTextInput label p, .stSelectbox label p {{ color: {MUTED} !important; font-size: 13px; letter-spacing: .3px; }}

/* ── Sekmeler ── */
.stTabs [data-baseweb="tab-list"] {{ gap: 6px; border-bottom: 1px solid rgba(212,175,55,0.2); }}
.stTabs [data-baseweb="tab"] {{ color: {MUTED}; font-weight: 600; }}
.stTabs [aria-selected="true"] {{ color: {BRASS_HI} !important; }}
.stTabs [data-baseweb="tab-highlight"] {{ background: {BRASS} !important; }}

/* ── Pencereler (delil incelemesi) ── */
div[data-testid="stDialog"] div[role="dialog"] {{
    background: linear-gradient(180deg, #161b26 0%, #0e1118 100%);
    border: 1px solid rgba(212,175,55,0.45);
    box-shadow: 0 30px 80px rgba(0,0,0,0.85);
}}
div[data-testid="stDialog"] h2 {{ font-family: 'Cinzel', serif; color: {BRASS_HI}; letter-spacing: 2px; }}

/* ── Ortak yapı taşları ── */
.g-eyebrow {{ font-family: 'Special Elite', monospace; color: {BRASS}; letter-spacing: 4px; font-size: 13px; }}
.g-title {{ font-family: 'Cinzel', serif; font-weight: 900; color: {BRASS_HI}; letter-spacing: 2px;
            text-shadow: 0 2px 18px rgba(212,175,55,0.25); line-height: 1.1; }}
.g-sub {{ color: {MUTED}; font-size: 15px; line-height: 1.6; }}
.g-panel {{ background: rgba(18,22,31,0.92); border: 1px solid rgba(212,175,55,0.22);
            border-radius: 12px; padding: 16px 18px; box-shadow: 0 12px 30px rgba(0,0,0,0.45); }}
.g-paper {{
    background:
        repeating-linear-gradient(0deg, rgba(0,0,0,0.025) 0 1px, transparent 1px 26px),
        radial-gradient(ellipse at 30% 20%, #f4ead1 0%, {PAPER} 60%, #d9c9a3 100%);
    color: {PAPER_INK};
    font-family: 'Special Elite', monospace;
    border-radius: 4px;
    box-shadow: 0 18px 40px rgba(0,0,0,0.6), inset 0 0 40px rgba(120,90,40,0.18);
    padding: 26px 30px;
}}
.g-section {{ font-family: 'Cinzel', serif; font-weight: 700; color: {BRASS}; letter-spacing: 2px;
              font-size: 15px; margin: 18px 0 10px 0; }}
.g-section::after {{ content: ""; display: block; height: 1px; margin-top: 6px;
                     background: linear-gradient(90deg, rgba(212,175,55,0.5), transparent); }}

.stamp {{
    display: inline-block; font-family: 'Special Elite', monospace; font-weight: 700;
    letter-spacing: 3px; border: 3px double currentColor;
    border-radius: 6px; padding: 2px 12px; transform: rotate(-6deg); opacity: 0.9;
}}
@keyframes stamp-slam {{
    0%   {{ transform: scale(2.6) rotate(-14deg); opacity: 0; }}
    60%  {{ transform: scale(0.92) rotate(-6deg); opacity: 1; }}
    100% {{ transform: scale(1) rotate(-6deg); opacity: 0.9; }}
}}
.stamp-slam {{ animation: stamp-slam .45s cubic-bezier(.2,.9,.3,1.3) both; }}
@keyframes shake {{
    0%, 100% {{ transform: translateX(0); }} 20%, 60% {{ transform: translateX(-7px); }}
    40%, 80% {{ transform: translateX(7px); }}
}}
.shake {{ animation: shake .4s ease both; }}
@keyframes fade-up {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
.fade-up {{ animation: fade-up .5s ease both; }}

.mugshot {{ display: block; width: 100%; border-radius: 8px; border: 1px solid rgba(212,175,55,0.3); }}
.stars {{ color: {BRASS_HI}; letter-spacing: 6px; font-size: 30px; text-shadow: 0 0 18px rgba(246,224,94,0.45); }}
.stars .off {{ color: #3a4150; text-shadow: none; }}
</style>
"""


def apply_base_theme() -> None:
    st.markdown(_BASE_CSS, unsafe_allow_html=True)


def esc(text) -> str:
    """HTML metin ve niteliklerinde güvenli kullanım için kaçış uygular."""
    return html.escape(str(text if text is not None else ""), quote=True)


def tr_upper(text) -> str:
    """Türkçe büyük harf: i → İ, ı → I (str.upper ve CSS i'yi I yapar)."""
    return str(text).replace("i", "İ").replace("ı", "I").upper()


def initials(name: str) -> str:
    parts = [p for p in str(name).split() if p]
    return tr_upper("".join(p[0] for p in parts[:2])) or "?"


_MUG_TINTS = ["#3b4a6b", "#5a3d4d", "#3f5a4a", "#5b4a33", "#4a3f6b", "#355860"]


def mugshot_svg(name: str, number: int | str = "", tint: str | None = None) -> str:
    """Portre görseli olmayan şüpheliler için sabıka fotoğrafı: boy çizgileri, siluet, isim levhası."""
    seed = int(hashlib.sha256(str(name).encode("utf-8")).hexdigest(), 16)
    default_tint = _MUG_TINTS[seed % len(_MUG_TINTS)]
    raw_tint = tint or default_tint
    safe_tint = raw_tint if _HEX_COLOR_RE.match(str(raw_tint)) else default_tint
    lines = "".join(
        f'<line x1="0" x2="200" y1="{y}" y2="{y}" stroke="rgba(255,255,255,0.10)" stroke-width="1"/>'
        f'<text x="6" y="{y - 3}" font-size="8" fill="rgba(255,255,255,0.28)" font-family="monospace">{190 - y}</text>'
        for y in range(30, 200, 20)
    )
    plate_no = esc(f"{number:03d}" if isinstance(number, int) else number)
    return f"""
<svg class="mugshot" viewBox="0 0 200 240" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(name)}">
  <defs>
    <radialGradient id="bg{seed % 9999}" cx="50%" cy="35%" r="75%">
      <stop offset="0%" stop-color="{safe_tint}"/><stop offset="100%" stop-color="#0b0e14"/>
    </radialGradient>
  </defs>
  <rect width="200" height="240" fill="url(#bg{seed % 9999})"/>
  {lines}
  <circle cx="100" cy="92" r="34" fill="#07090d" opacity="0.92"/>
  <path d="M38 200 C44 150 70 132 100 132 C130 132 156 150 162 200 Z" fill="#07090d" opacity="0.92"/>
  <text x="100" y="104" text-anchor="middle" font-family="Cinzel, serif" font-weight="800"
        font-size="30" fill="rgba(246,224,94,0.85)">{esc(initials(name))}</text>
  <rect x="34" y="196" width="132" height="34" rx="2" fill="#0b0e14" stroke="rgba(212,175,55,0.6)"/>
  <text x="100" y="211" text-anchor="middle" font-family="monospace" font-size="10"
        fill="#e2e8f0">{esc(tr_upper(name)[:20])}</text>
  <text x="100" y="224" text-anchor="middle" font-family="monospace" font-size="9"
        fill="rgba(212,175,55,0.9)">NO. {plate_no}</text>
</svg>"""


def stars_html(count: int, total: int = 3) -> str:
    on = "★" * count
    off = "★" * (total - count)
    return f'<span class="stars">{on}<span class="off">{off}</span></span>'


def level_color(level: str) -> str:
    return {"KOLAY": "#68d391", "ORTA": "#f6ad55", "ZOR": "#fc8181"}.get(str(level).upper(), MUTED)


ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


def _safe_asset_path(name: str) -> Path | None:
    """Path traversal saldırılarına karşı dosyanın assets/ klasörü içinde kaldığını doğrular."""
    if not name:
        return None
    base = ASSETS_DIR.resolve()
    target = (base / name).resolve()
    if base not in target.parents or not target.is_file():
        return None
    return target


@st.cache_data(show_spinner=False)
def asset_b64(name: str) -> str:
    """assets/ altındaki bir dosyayı base64 olarak döndürür (yoksa boş metin)."""
    path = _safe_asset_path(name)
    if path is not None:
        return base64.b64encode(path.read_bytes()).decode()
    return ""


def asset_path(name: str) -> str | None:
    path = _safe_asset_path(name)
    return str(path) if path is not None else None


def raw_html(markup: str) -> None:
    """HTML'i boş satır ve girinti olmadan basar.

    Markdown, HTML bloğundaki boş bir satırdan sonra gelen girintili satırları kod bloğu
    sanar ve etiketleri metin olarak gösterir; boş gelen bir değişken bunu tetiklerdi.
    """
    st.markdown("\n".join(line.strip() for line in markup.splitlines() if line.strip()),
                unsafe_allow_html=True)
