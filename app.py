import os
import sys
import streamlit as st

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db.db import init_db, get_scenarios, create_session, get_clue, get_room
from ui.room_view import render_room_view, get_cached_base64_file

st.set_page_config(page_title="Dedektif Oyunu", page_icon="🕵️", layout="wide")

init_db(seed=False)


def apply_hub_theme():
    """Anasayfa vaka seçki ekranı stilleri."""
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Courier+Prime:ital,wght@0,400;0,700;1,400&family=Inter:wght@400;500;600&display=swap');

        .stApp {
            background-color: #0b0e14;
            font-family: 'Inter', sans-serif;
            color: #e2e8f0;
        }
        .hub-hero {
            background: linear-gradient(135deg, rgba(20, 24, 33, 0.96) 0%, rgba(34, 27, 22, 0.92) 100%);
            border: 1px solid rgba(212, 175, 55, 0.45);
            border-bottom: 3px solid #d4af37;
            border-radius: 14px;
            padding: 24px 28px;
            margin-bottom: 24px;
            box-shadow: 0 14px 36px rgba(0, 0, 0, 0.75);
            text-align: center;
        }
        .hub-title {
            font-family: 'Cinzel', serif;
            font-size: 30px;
            font-weight: 800;
            color: #f6e05e;
            letter-spacing: 2px;
            margin-bottom: 6px;
        }
        .hub-subtitle {
            font-size: 14px;
            color: #cbd5e0;
            max-width: 720px;
            margin: 0 auto;
            line-height: 1.55;
        }
        .case-card {
            background: rgba(18, 22, 31, 0.95);
            border: 1px solid rgba(212, 175, 55, 0.35);
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.75);
            transition: transform 0.2s ease, border-color 0.2s ease;
            margin-bottom: 10px;
        }
        .case-card:hover {
            transform: translateY(-3px);
            border-color: #f6e05e;
        }
        .case-card-selected {
            border: 2px solid #f6e05e !important;
            box-shadow: 0 0 20px rgba(246, 224, 94, 0.28) !important;
        }
        .case-card-cover-link {
            display: block;
            position: relative;
            width: 100%;
            height: 205px;
            background-size: cover;
            background-position: center;
            text-decoration: none !important;
            border-bottom: 1px solid rgba(212, 175, 55, 0.3);
        }
        .case-card-overlay {
            position: absolute;
            inset: 0;
            background: linear-gradient(180deg, rgba(11,14,20,0.12) 0%, rgba(11,14,20,0.88) 100%);
            display: flex;
            align-items: flex-end;
            justify-content: space-between;
            padding: 12px 14px;
        }
        .case-card-body {
            padding: 14px 16px 16px 16px;
        }
        .case-card-title {
            font-family: 'Cinzel', serif;
            font-size: 18px;
            font-weight: 700;
            color: #f6e05e;
            margin-bottom: 6px;
        }
        .case-card-desc {
            font-size: 13px;
            color: #cbd5e0;
            line-height: 1.5;
            min-height: 70px;
        }
        .badge-easy {
            background: rgba(56, 161, 105, 0.25);
            color: #9ae6b4;
            border: 1px solid #68d391;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 700;
        }
        .badge-medium {
            background: rgba(214, 158, 46, 0.25);
            color: #fbd38d;
            border: 1px solid #f6ad55;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 700;
        }
        .badge-hard {
            background: rgba(197, 48, 48, 0.28);
            color: #feb2b2;
            border: 1px solid #fc8181;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 700;
        }
        </style>
    """, unsafe_allow_html=True)


# ── Session state başlangıç değerleri ─────────────────────────────────────────
if "session_id" not in st.session_state:
    st.session_state.session_id = None

if "page" not in st.session_state:
    st.session_state.page = "home"  # "home" | "game" | "end"

if "active_scenario_slug" not in st.session_state:
    st.session_state.active_scenario_slug = "easy_karaca"

if "player_name" not in st.session_state:
    st.session_state.player_name = ""


def _badge_for_level(level: str) -> str:
    return {
        "KOLAY": "badge-easy",
        "ORTA": "badge-medium",
        "ZOR": "badge-hard",
    }.get(level, "badge-easy")


# ── Sayfa yönlendirme ─────────────────────────────────────────────────────────
def show_home():
    # Büyüteçten (?clue_id=...) tam sayfa yenilemesiyle gelindiyse oyun ekranına geri dön
    raw_clue_id = st.query_params.get("clue_id")
    if raw_clue_id:
        try:
            clue_row = get_clue(int(raw_clue_id))
            if clue_row:
                room_row = get_room(int(clue_row["room_id"]))
                if room_row:
                    st.session_state.active_scenario_slug = room_row["scenario_key"]
                    st.session_state.page = "game"
                    st.rerun()
        except (TypeError, ValueError):
            pass

    apply_hub_theme()
    assets_dir = os.path.join(os.path.dirname(__file__), "assets")
    scenarios = [dict(r) for r in get_scenarios()]

    clicked_slug = st.query_params.get("scenario_slug")
    if clicked_slug:
        matched = next((s for s in scenarios if s["slug"] == clicked_slug), None)
        if matched:
            if matched["is_ready"]:
                st.session_state.active_scenario_slug = clicked_slug
                st.query_params.clear()
                st.rerun()
            else:
                st.query_params.clear()
                st.toast("Bu seviye için yeni odalar ve deliller yakında eklenecek.", icon="🔒")

    st.markdown("""
        <div class="hub-hero">
            <div class="hub-title">🕵️ DEDEKTİF VAKA ARŞİVİ</div>
            <div class="hub-subtitle">
                Kolay, Orta ve Zor seviyelerden bir vaka seç, dedektif adını gir ve soruşturmaya başla.
            </div>
        </div>
    """, unsafe_allow_html=True)

    cols = st.columns(3, gap="large")
    for idx, sc in enumerate(scenarios[:3]):
        img_path = os.path.join(assets_dir, sc.get("cover_image") or "")
        img_b64 = get_cached_base64_file(img_path)
        cover_style = (
            f"background-image: url('data:image/jpeg;base64,{img_b64}');"
            if img_b64
            else "background: linear-gradient(135deg, #1b2230 0%, #2d2419 100%);"
        )
        selected_cls = (
            "case-card-selected"
            if st.session_state.active_scenario_slug == sc["slug"]
            else ""
        )
        hint_html = (
            "<span style='font-size:11px; color:#f6e05e; font-weight:600;'>🔍 Seçmek için tıkla</span>"
            if sc["is_ready"]
            else "<span style='font-size:11px; color:#a0aec0;'>🔒 Yakında</span>"
        )

        with cols[idx]:
            st.markdown(f"""
                <div class="case-card {selected_cls}">
                    <a class="case-card-cover-link" href="?scenario_slug={sc['slug']}" target="_self" style="{cover_style}">
                        <div class="case-card-overlay">
                            <span class="{_badge_for_level(sc['level'])}">{sc['level']}</span>
                            {hint_html}
                        </div>
                    </a>
                    <div class="case-card-body">
                        <div class="case-card-title">{sc['title']}</div>
                        <div class="case-card-desc">{sc['summary']}</div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    selected_sc = next(
        (s for s in scenarios if s["slug"] == st.session_state.active_scenario_slug),
        scenarios[0] if scenarios else None,
    )

    if selected_sc:
        st.caption(f"Seçili Vaka: **{selected_sc['title']}** ({selected_sc['level']})")

    c_name, c_btn = st.columns([2.2, 1])
    with c_name:
        entered_name = st.text_input(
            "Adınız",
            value=st.session_state.player_name,
            placeholder="Dedektif adını gir...",
        )
        st.session_state.player_name = entered_name.strip()

    with c_btn:
        st.write("")
        st.write("")
        can_start = bool(st.session_state.player_name) and bool(selected_sc and selected_sc["is_ready"])
        if st.button("Oyunu Başlat", disabled=not can_start, use_container_width=True):
            st.session_state.session_id = create_session(
                st.session_state.player_name,
                scenario_key=selected_sc["slug"],
            )
            st.session_state.page = "game"
            st.query_params.clear()
            st.rerun()


def show_game():
    # TODO: K6 (ui/suspect_view.py) hazır olunca sorgu ekranı bağlantısı eklenecek
    render_room_view(
        session_id=st.session_state.session_id,
        scenario_id=st.session_state.active_scenario_slug or "easy_karaca",
    )


def show_end():
    # TODO: K7 kazanma/kaybetme ekranını buraya ekler
    st.info("Oyun sonu ekranı henüz hazır değil.")
    if st.button("Yeniden Oyna"):
        st.session_state.page = "home"
        st.session_state.session_id = None
        st.query_params.clear()
        st.rerun()


# ── Router ────────────────────────────────────────────────────────────────────
page = st.session_state.page

if page == "home":
    show_home()
elif page == "game":
    show_game()
elif page == "end":
    show_end()