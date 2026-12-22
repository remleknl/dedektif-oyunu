import os
import sys
from pathlib import Path

import streamlit as st

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db.auth import (
    get_or_create_user_session,
    has_active_session,
    resolve_login_token,
    restart_user_session,
    revoke_login_token,
)
from db.db import get_clue, get_connection, get_room, init_db
from db.env import load_env_file
from ui.accusation_view import show_accusation
from ui.end_view import show_end
from ui.game_guide import brief_needed, render_brief_screen, render_hud
from ui.notebook import render_notebook
from ui.room_view import render_room_view
from ui.start_view import render_start_screen
from ui.suspect_view import render_suspect_view
from ui.theme import apply_base_theme, esc
from ui.title_view import render_title_screen

FAVICON_PATH = Path(__file__).parent / "assets" / "favicon.png"

st.set_page_config(
    page_title="Dedektif: Vaka Arşivi",
    page_icon=str(FAVICON_PATH) if FAVICON_PATH.exists() else "🕵️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

load_env_file()  # .env içindeki SMTP ayarları (şifre sıfırlama e-postası)
init_db(seed=True)
apply_base_theme()


# ── Session state başlangıç değerleri ─────────────────────────────────────────
if "session_id" not in st.session_state:
    st.session_state.session_id = None

if "page" not in st.session_state:
    st.session_state.page = "home"  # "home" | "game" | "end"

if "active_scenario_slug" not in st.session_state:
    st.session_state.active_scenario_slug = None

if "player_name" not in st.session_state:
    st.session_state.player_name = ""

if "current_user" not in st.session_state:
    st.session_state.current_user = None

if "auth_token" not in st.session_state:
    st.session_state.auth_token = None

# Büyüteç bağlantısıyla tam sayfa yenilemesi olduysa kullanıcıyı jetondan geri yükle
if not st.session_state.current_user:
    url_token = st.query_params.get("t")
    with get_connection() as conn:
        restored = resolve_login_token(conn, url_token)
    if restored:
        st.session_state.current_user = restored
        st.session_state.player_name = restored["username"]
        st.session_state.auth_token = url_token

# Büyüteçten (?clue_id=...) tam sayfa yenilemesiyle gelindiyse oyun ekranına geri dön
raw_clue_id = st.query_params.get("clue_id")
if raw_clue_id:
    clue_izinli = False
    try:
        clue_row = get_clue(int(raw_clue_id))
        room_row = get_room(int(clue_row["room_id"])) if clue_row else None
        user = st.session_state.current_user
        if room_row and user:
            with get_connection() as conn:
                # Giriş yapmış olmalı ve bu vakada zaten aktif bir oturumu olmalı
                clue_izinli = has_active_session(
                    conn, int(user["id"]), room_row["scenario_key"]
                )
                if clue_izinli:
                    st.session_state.active_scenario_slug = room_row["scenario_key"]
                    st.session_state.page = "game"
                    st.session_state.goto_tab = "🔎 Olay Yeri"
                    if not st.session_state.session_id:
                        sid, _ = get_or_create_user_session(
                            conn=conn,
                            user_id=int(user["id"]),
                            player_name=user["username"],
                            scenario_key=room_row["scenario_key"],
                        )
                        st.session_state.session_id = sid
    except (TypeError, ValueError):
        pass
    if not clue_izinli:
        # Geçersiz ya da yetkisiz bağlantı: sadece clue_id silinir, giriş jetonu kalır
        st.query_params.pop("clue_id", None)


def _open_scenario_for_user(user: dict, scenario_slug: str, force_restart: bool = False):
    with get_connection() as conn:
        if force_restart:
            session_id = restart_user_session(
                conn=conn,
                user_id=int(user["id"]),
                player_name=user["username"],
                scenario_key=scenario_slug,
            )
            resumed = False
        else:
            session_id, resumed = get_or_create_user_session(
                conn=conn,
                user_id=int(user["id"]),
                player_name=user["username"],
                scenario_key=scenario_slug,
            )
    st.session_state.active_scenario_slug = scenario_slug
    st.session_state.session_id = session_id
    st.session_state.player_name = user["username"]
    st.session_state.page = "game"
    # Önceki vakadan kalan oyun içi durumları temizle
    for key in ("fail_count", "last_fail", "active_suspect_clue", "accused_suspect_id",
                "interrogated_suspect", "room_id_selector"):
        st.session_state.pop(key, None)
    st.query_params.clear()
    if force_restart:
        st.toast("Vaka sıfırdan başlatıldı!", icon="🔄")
    elif resumed:
        st.toast("Kaldığın yerden devam ediliyor!", icon="▶️")
    st.rerun()


# ── Ekranlar ──────────────────────────────────────────────────────────────────
def _logout():
    revoke_login_token(st.session_state.auth_token)
    st.session_state.auth_token = None
    st.session_state.current_user = None
    st.session_state.session_id = None
    st.session_state.active_scenario_slug = None
    st.session_state.player_name = ""
    st.session_state.page = "home"
    st.query_params.clear()
    st.rerun()


def show_home(user: dict):
    c_brand, c_badge, c_out = st.columns([5, 2.2, 1], vertical_alignment="center")
    with c_brand:
        st.markdown('<div class="g-title" style="font-size:26px">🕵️ DEDEKTİF: VAKA ARŞİVİ</div>', unsafe_allow_html=True)
    with c_badge:
        st.markdown(
            f'<div class="g-panel" style="padding:8px 14px; text-align:right">'
            f'<span class="g-eyebrow" style="font-size:11px">DEDEKTİF ROZETİ</span><br>'
            f'<b style="color:#f6e05e">{esc(user["username"])}</b></div>',
            unsafe_allow_html=True,
        )
    with c_out:
        if st.button("Çıkış Yap", width="stretch"):
            _logout()

    scenario_slug, force_restart = render_start_screen(int(user["id"]))
    if scenario_slug:
        _open_scenario_for_user(user, scenario_slug, force_restart=force_restart)


GAME_TABS = ["🔎 Olay Yeri", "🗣️ Sorgu Odası", "📓 Not Defteri", "⚖️ Suçlama"]


def show_game():
    session_id = st.session_state.session_id
    scenario_slug = st.session_state.active_scenario_slug or "easy_karaca"

    # Başka bir ekran (ör. delil penceresindeki "Çantaya Koy ve Sorgula") sekme değiştirmek
    # isterse goto_tab'i ayarlar; widget oluşturulmadan önce uygulanmalı.
    pending_tab = st.session_state.pop("goto_tab", None)
    if pending_tab in GAME_TABS:
        st.session_state.game_tab = pending_tab
    if st.session_state.get("game_tab") not in GAME_TABS:
        st.session_state.game_tab = GAME_TABS[0]

    # Yeni vakada önce tam ekran brifing; oyun alanı ancak "Soruşturmaya Başla"dan sonra açılır.
    if brief_needed(session_id):
        render_brief_screen(session_id, scenario_slug)
        return

    render_hud(
        session_id,
        scenario_slug,
        tabs=GAME_TABS,
        current_tab=st.session_state.game_tab,
        step_tabs={"room": GAME_TABS[0], "suspects": GAME_TABS[1], "accuse": GAME_TABS[3]},
        reference_tab=GAME_TABS[2],
    )

    tab = st.radio(
        "Bölüm",
        GAME_TABS,
        key="game_tab",
        horizontal=True,
        label_visibility="collapsed",
    )

    if tab == "🔎 Olay Yeri":
        render_room_view(session_id=session_id, scenario_id=scenario_slug)
    elif tab == "🗣️ Sorgu Odası":
        render_suspect_view(session_id, scenario_key=scenario_slug)
    elif tab == "📓 Not Defteri":
        render_notebook(session_id)
    else:
        show_accusation()


def _replay():
    st.session_state.session_id = None
    st.session_state.page = "home"
    st.session_state.game_tab = GAME_TABS[0]
    st.query_params.clear()
    st.rerun()


# ── Router ────────────────────────────────────────────────────────────────────
current_user = st.session_state.current_user
if not current_user:
    render_title_screen()
else:
    page = st.session_state.page
    if page == "home":
        show_home(current_user)
    elif page == "game":
        show_game()
    elif page == "end":
        show_end(on_replay=_replay)
