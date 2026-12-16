import os
import sys
from textwrap import dedent

import streamlit as st

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db.auth import (
    create_reset_code,
    get_or_create_user_session,
    issue_login_token,
    login_user,
    register_user,
    reset_password_with_code,
    resolve_login_token,
    restart_user_session,
    revoke_login_token,
)
from db.db import get_clue, get_connection, get_room, get_session, get_suspect, init_db
from engine.clue_engine import get_collected_clues
from engine.contradiction import get_caught_contradictions
from ui.accusation_view import show_accusation
from ui.game_guide import brief_needed, render_brief_screen, render_hud
from ui.notebook import render_notebook
from ui.room_view import render_case_sidebar, render_room_view
from ui.start_view import render_start_screen
from ui.suspect_view import render_suspect_view

st.set_page_config(page_title="Dedektif Oyunu", page_icon="🕵️", layout="wide")

init_db(seed=True)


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
        .case-card-cover {
            position: relative;
            width: 100%;
            height: 205px;
            background-size: cover;
            background-position: center;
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
    try:
        clue_row = get_clue(int(raw_clue_id))
        if clue_row:
            room_row = get_room(int(clue_row["room_id"]))
            if room_row:
                st.session_state.active_scenario_slug = room_row["scenario_key"]
                st.session_state.page = "game"
                st.session_state.goto_tab = "🔎 Olay Yeri"
                if st.session_state.current_user and not st.session_state.session_id:
                    with get_connection() as conn:
                        sid, _ = get_or_create_user_session(
                            conn=conn,
                            user_id=int(st.session_state.current_user["id"]),
                            player_name=st.session_state.current_user["username"],
                            scenario_key=room_row["scenario_key"],
                        )
                    st.session_state.session_id = sid
    except (TypeError, ValueError):
        pass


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
    st.query_params.clear()
    if force_restart:
        st.toast("Vaka sıfırdan başlatıldı!", icon="🔄")
    elif resumed:
        st.toast("Kaldığın yerden devam ediliyor!", icon="▶️")
    st.rerun()


def render_auth_screen():
    """Kullanıcı Girişi, Profil Oluşturma ve 6 Haneli Kodla Şifre Sıfırlama Ekranı."""
    apply_hub_theme()
    st.markdown(
        """
        <div class="hub-hero">
            <div class="hub-title">🕵️ DEDEKTİF PROFİL GİRİŞİ</div>
            <div class="hub-subtitle">
                Profilinle giriş yaparak kaldığın yerden devam et, yeni dedektif profili oluştur
                veya doğrulama koduyla şifreni sıfırla.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_login, tab_register, tab_reset = st.tabs(
        ["🔑 Giriş Yap", "🆕 Profil Oluştur", "📩 Şifremi Unuttum"]
    )

    with tab_login:
        with st.form("login_form", clear_on_submit=False):
            identifier = st.text_input("Kullanıcı Adı veya E-posta")
            password = st.text_input("Şifre", type="password")
            submitted = st.form_submit_button("Giriş Yap", width="stretch")

        if submitted:
            with get_connection() as conn:
                user, msg = login_user(conn, identifier, password)
            if user:
                st.session_state.current_user = user
                st.session_state.player_name = user["username"]
                st.session_state.active_scenario_slug = None
                st.session_state.auth_token = issue_login_token(user["id"])
                st.session_state.page = "home"
                st.rerun()
            else:
                st.error(msg)

    with tab_register:
        with st.form("register_form", clear_on_submit=True):
            reg_username = st.text_input("Kullanıcı Adı (en az 3 karakter)")
            reg_email = st.text_input("E-posta Adresi")
            reg_password = st.text_input("Şifre (en az 6 karakter)", type="password")
            reg_password_2 = st.text_input("Şifre Tekrar", type="password")
            reg_submitted = st.form_submit_button("Profil Oluştur", width="stretch")

        if reg_submitted:
            if reg_password != reg_password_2:
                st.error("Şifreler birbiriyle eşleşmiyor.")
            else:
                with get_connection() as conn:
                    ok, msg = register_user(conn, reg_username, reg_email, reg_password)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)

    with tab_reset:
        st.caption("1. Adım: Kayıtlı e-posta adresini girip 6 haneli doğrulama kodu oluştur.")
        reset_email = st.text_input("E-posta Adresin", key="reset_email_input")

        if st.button("6 Haneli Doğrulama Kodu Gönder", width="stretch"):
            with get_connection() as conn:
                code, msg = create_reset_code(conn, reset_email)
            if code:
                st.session_state["last_reset_code"] = code
                st.success(msg)
                st.info(f"Doğrulama kodun: **{code}** (10 dakika geçerli)")
            else:
                st.error(msg)

        st.markdown("---")
        st.caption("2. Adım: 6 haneli kodu ve yeni şifreni girerek şifreni güncelle.")
        with st.form("reset_confirm_form", clear_on_submit=True):
            confirm_email = st.text_input("E-posta Adresi", value=reset_email)
            code_input = st.text_input("6 Haneli Kod", max_chars=6)
            new_pw = st.text_input("Yeni Şifre (en az 6 karakter)", type="password")
            new_pw_2 = st.text_input("Yeni Şifre Tekrar", type="password")
            confirm_btn = st.form_submit_button("Şifreyi Güncelle", width="stretch")

        if confirm_btn:
            if new_pw != new_pw_2:
                st.error("Yeni şifreler birbiriyle eşleşmiyor.")
            else:
                with get_connection() as conn:
                    ok, msg = reset_password_with_code(conn, confirm_email, code_input, new_pw)
                if ok:
                    st.session_state.pop("last_reset_code", None)
                    st.success(msg)
                else:
                    st.error(msg)


def _render_user_bar(user: dict):
    c_info, c_logout = st.columns([4.5, 1])
    with c_info:
        st.caption(f"🕵️ Dedektif Profili: **{user['username']}**")
    with c_logout:
        if st.button("Çıkış Yap", width="stretch"):
            revoke_login_token(st.session_state.auth_token)
            st.session_state.auth_token = None
            st.session_state.current_user = None
            st.session_state.session_id = None
            st.session_state.active_scenario_slug = None
            st.session_state.player_name = ""
            st.session_state.page = "home"
            st.query_params.clear()
            st.rerun()


# ── Sayfa yönlendirme ─────────────────────────────────────────────────────────
def show_home(user: dict):
    apply_hub_theme()
    _render_user_bar(user)

    st.markdown("""
        <div class="hub-hero">
            <div class="hub-title">🕵️ DEDEKTİF VAKA ARŞİVİ</div>
            <div class="hub-subtitle">
                Kaldığın yerden devam et veya vakayı sıfırdan tekrar başlat.
            </div>
        </div>
    """, unsafe_allow_html=True)

    scenario_slug, force_restart = render_start_screen(int(user["id"]))
    if scenario_slug:
        _open_scenario_for_user(user, scenario_slug, force_restart=force_restart)


GAME_TABS = ["🔎 Olay Yeri", "🗣️ Sorgu Odası", "📓 Not Defteri", "⚖️ Suçlama"]


def show_game():
    session_id = st.session_state.session_id
    scenario_slug = st.session_state.active_scenario_slug or "easy_karaca"

    # Başka bir ekran (ör. delil penceresindeki "Şüpheliye Sor") sekme değiştirmek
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

    render_case_sidebar(session_id, scenario_slug)


# Senaryoya özel kapanış metinleri. Katilin adı her zaman veritabanından
# (suspects.is_killer) okunur; burada yalnızca olayın anlatımı durur.
SCENARIO_EPILOGUES = {
    "easy_karaca": dedent(
        """
        **Kurban:** Selim Karaca

        **Olayın Gerçek Yüzü:**
        Mutfak çizelgesine göre saat 23.00'te çalışma odasına kahve servisi yapıldı.
        Gece servisinden sorumlu **Banu Tekin**, kilerdeki zirai böcek zehrini bu kahveye
        karıştırdı ve boşalttığı şişeyi kiler dolabının arkasına sakladı. Fincandaki acı
        badem kokusu zehrin kahveye sonradan katıldığını gösteriyordu.

        Şoför **Murat Çelik** o gece balkon kapısından gizlice içeri girmişti ve bunu
        sakladı; ancak cinayetle bir ilgisi yoktu. **Aylin Karaca** ise babasının
        yırtılmış mektubu yüzünden şüphe çekse de masumdu.
        """
    ),
}


def _killer_name(scenario_key: str) -> str:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT name FROM suspects WHERE scenario_key = ? AND is_killer = 1 LIMIT 1",
            (scenario_key,),
        ).fetchone()
    return row["name"] if row else "Bilinmiyor"


def show_end():
    session_id = st.session_state.get("session_id")
    session_row = get_session(session_id) if session_id else None

    if session_row is None or session_row["status"] == "active":
        st.info("Bu vaka henüz sonuçlanmadı.")
        if st.button("Vakaya Dön"):
            st.session_state.page = "game" if session_row else "home"
            st.rerun()
        return

    scenario_key = session_row["scenario_key"]
    is_won = session_row["status"] == "won"
    accused = get_suspect(session_row["accusation_suspect_id"]) if session_row["accusation_suspect_id"] else None
    accused_name = accused["name"] if accused else "Bilinmiyor"
    killer_name = _killer_name(scenario_key)

    st.markdown(
        "<h1 style='text-align: center;'>📋 Vaka Raporu</h1>",
        unsafe_allow_html=True,
    )
    st.divider()

    # 1. Kazanma / Kaybetme
    if is_won:
        st.balloons()
        st.success("🎉 **TEBRİKLER DEDEKTİF! GERÇEK KATİLİ YAKALADINIZ.**")
        st.markdown("### ⚖️ Adalet Yerini Buldu!")
    else:
        st.error("❌ **YANLIŞ SUÇLAMA! GERÇEK KATİL MALİKANEDEN KAÇTI.**")
        st.markdown("### 🌧️ Dava Başarısız Oldu")

    st.markdown(f"Suçladığınız kişi: **{accused_name}**  \nGerçek katil: **{killer_name}**")
    epilogue = SCENARIO_EPILOGUES.get(scenario_key)
    if epilogue:
        st.markdown(epilogue)

    st.write("")
    st.subheader("📊 Soruşturma Özeti")

    # 2. Toplanan ipuçları ve yakalanan çelişkiler
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 🔍 Toplanan Deliller")
        collected_clues = get_collected_clues(session_id)
        if collected_clues:
            for clue in collected_clues:
                st.markdown(f"- **{clue['name']}:** *{clue['description']}*")
        else:
            st.info("Hiç ipucu toplanmadı.")

    with col2:
        st.markdown("#### ⚡ Yakalanan Çelişkiler")
        contradictions = get_caught_contradictions(session_id)
        if contradictions:
            for item in contradictions:
                st.markdown(f"- ⚠️ {item['explanation']}")
        else:
            st.warning("Hiçbir çelişki yakalanmadı.")

    st.divider()

    # 3. Yeniden oyna
    _, col_center, _ = st.columns([1, 2, 1])
    with col_center:
        if st.button("🔄 Yeniden Oyna", width="stretch", type="primary"):
            st.session_state.session_id = None
            st.session_state.page = "home"
            st.session_state.game_tab = GAME_TABS[0]
            st.query_params.clear()
            st.rerun()


# ── Router ────────────────────────────────────────────────────────────────────
current_user = st.session_state.current_user
if not current_user:
    render_auth_screen()
else:
    page = st.session_state.page
    if page == "home":
        show_home(current_user)
    elif page == "game":
        show_game()
    elif page == "end":
        show_end()