import os
import sys
import streamlit as st

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db.auth import (
    create_reset_code,
    get_or_create_user_session,
    login_user,
    register_user,
    reset_password_with_code,
    restart_user_session,
)
from db.db import get_clue, get_connection, get_room, get_scenarios, init_db
from ui.room_view import get_cached_base64_file, render_room_view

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


def _restore_user_from_db(uid_value: str | None = None) -> dict | None:
    """Tam sayfa yenilemesinde kullanıcıyı uid veya en son oturum üzerinden geri yükler."""
    with get_connection() as conn:
        if uid_value:
            try:
                row = conn.execute(
                    "SELECT id, username, email FROM users WHERE id = ?",
                    (int(uid_value),),
                ).fetchone()
                if row:
                    return {"id": row["id"], "username": row["username"], "email": row["email"]}
            except (TypeError, ValueError):
                pass

        last_row = conn.execute(
            """
            SELECT u.id, u.username, u.email
            FROM game_sessions gs
            JOIN users u ON u.id = gs.user_id
            WHERE gs.user_id IS NOT NULL
            ORDER BY gs.id DESC
            LIMIT 1
            """
        ).fetchone()
        if last_row:
            return {
                "id": last_row["id"],
                "username": last_row["username"],
                "email": last_row["email"],
            }

        single_user = conn.execute(
            "SELECT id, username, email FROM users ORDER BY id DESC LIMIT 1"
        ).fetchone()
        if single_user:
            return {
                "id": single_user["id"],
                "username": single_user["username"],
                "email": single_user["email"],
            }
    return None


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

if "logged_out_explicitly" not in st.session_state:
    st.session_state.logged_out_explicitly = False

# Tam sayfa yenilemesinde kullanıcıyı geri yükle (bilinçli çıkış yapılmadıysa)
if not st.session_state.current_user and not st.session_state.logged_out_explicitly:
    restored = _restore_user_from_db(st.query_params.get("uid"))
    if restored:
        st.session_state.current_user = restored
        st.session_state.player_name = restored["username"]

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


def _badge_for_level(level: str) -> str:
    return {
        "KOLAY": "badge-easy",
        "ORTA": "badge-medium",
        "ZOR": "badge-hard",
    }.get(level, "badge-easy")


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
            submitted = st.form_submit_button("Giriş Yap", use_container_width=True)

        if submitted:
            with get_connection() as conn:
                user, msg = login_user(conn, identifier, password)
            if user:
                st.session_state.current_user = user
                st.session_state.player_name = user["username"]
                st.session_state.active_scenario_slug = None
                st.session_state.logged_out_explicitly = False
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
            reg_submitted = st.form_submit_button("Profil Oluştur", use_container_width=True)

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

        if st.button("6 Haneli Doğrulama Kodu Gönder", use_container_width=True):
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
            confirm_btn = st.form_submit_button("Şifreyi Güncelle", use_container_width=True)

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
        if st.button("Çıkış Yap", use_container_width=True):
            st.session_state.current_user = None
            st.session_state.session_id = None
            st.session_state.active_scenario_slug = None
            st.session_state.player_name = ""
            st.session_state.logged_out_explicitly = True
            st.session_state.page = "home"
            st.query_params.clear()
            st.rerun()


# ── Sayfa yönlendirme ─────────────────────────────────────────────────────────
def show_home(user: dict):
    apply_hub_theme()
    _render_user_bar(user)

    assets_dir = os.path.join(os.path.dirname(__file__), "assets")
    scenarios = [dict(r) for r in get_scenarios()]

    st.markdown("""
        <div class="hub-hero">
            <div class="hub-title">🕵️ DEDEKTİF VAKA ARŞİVİ</div>
            <div class="hub-subtitle">
                Kaldığın yerden devam et veya vakayı sıfırdan tekrar başlat.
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
        status_html = (
            "<span style='font-size:11px; color:#f6e05e; font-weight:600;'>▶ Hazır</span>"
            if sc["is_ready"]
            else "<span style='font-size:11px; color:#a0aec0;'>🔒 Yakında</span>"
        )

        with cols[idx]:
            st.markdown(f"""
                <div class="case-card">
                    <div class="case-card-cover" style="{cover_style}">
                        <div class="case-card-overlay">
                            <span class="{_badge_for_level(sc['level'])}">{sc['level']}</span>
                            {status_html}
                        </div>
                    </div>
                    <div class="case-card-body">
                        <div class="case-card-title">{sc['title']}</div>
                        <div class="case-card-desc">{sc['summary']}</div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

            if sc["is_ready"]:
                b_cont, b_restart = st.columns(2)
                with b_cont:
                    if st.button("Kaldığım Yerden Devam Et", key=f"cont_sc_{sc['slug']}", use_container_width=True):
                        _open_scenario_for_user(user, sc["slug"], force_restart=False)
                with b_restart:
                    if st.button("Tekrar Başla", key=f"restart_sc_{sc['slug']}", use_container_width=True):
                        _open_scenario_for_user(user, sc["slug"], force_restart=True)
            else:
                st.button("🔒 Yakında", key=f"locked_sc_{sc['slug']}", disabled=True, use_container_width=True)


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