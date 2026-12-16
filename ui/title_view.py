"""Açılış ekranı: oyun logosu, atmosfer ve dedektif girişi (giriş / kayıt / şifre sıfırlama)."""
from __future__ import annotations

import streamlit as st

from db.auth import (
    create_reset_code,
    issue_login_token,
    login_user,
    register_user,
    reset_password_with_code,
)
from db.db import get_connection
from ui.theme import BRASS, asset_b64, raw_html

_CSS = """
<style>
.title-hero {
    position: relative; overflow: hidden; border-radius: 16px; margin-bottom: 26px;
    min-height: 330px; display: flex; flex-direction: column; justify-content: flex-end;
    padding: 34px 40px; border: 1px solid rgba(212,175,55,0.35);
    box-shadow: 0 30px 70px rgba(0,0,0,0.8);
    background-size: cover; background-position: center 40%;
}
.title-hero::before {
    content: ""; position: absolute; inset: 0;
    background: linear-gradient(180deg, rgba(10,12,16,0.15) 0%, rgba(10,12,16,0.65) 55%, rgba(10,12,16,0.97) 100%);
}
.title-hero > * { position: relative; }
.title-logo { font-size: 74px; }
.title-tag { font-family: 'Special Elite', monospace; color: #e2e8f0; font-size: 18px; letter-spacing: 1px;
             margin-top: 10px; opacity: .92; }
@keyframes flicker { 0%, 100% { opacity: 1 } 45% { opacity: .92 } 50% { opacity: .55 } 55% { opacity: .95 } }
.title-flicker { animation: flicker 4s infinite; }
.badge-card { text-align: center; padding: 6px 0 2px 0; }
.badge-card .g-eyebrow { font-size: 12px; }
</style>
"""


def render_title_screen() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)
    bg = asset_b64("room_calisma.jpg")
    bg_style = f"background-image: url('data:image/jpeg;base64,{bg}');" if bg else ""
    raw_html(f"""
        <div class="title-hero" style="{bg_style}">
            <div class="g-eyebrow">FIRTINALI BİR GECE · BİR CESET · ÜÇ ŞÜPHELİ</div>
            <div class="g-title title-logo title-flicker">DEDEKTİF</div>
            <div class="title-tag">Gerçek, yalanların arasında saklı. Delilleri topla, yalanı yakala, katili bul.</div>
        </div>
    """)

    _, center, _ = st.columns([1, 1.5, 1])
    with center:
        raw_html(f"""
            <div class="badge-card">
                <div class="g-eyebrow" style="color:{BRASS}">◆ DEDEKTİF ROZETİNİ GÖSTER ◆</div>
            </div>
        """)
        tab_login, tab_register, tab_reset = st.tabs(
            ["🔑 Giriş Yap", "🆕 Profil Oluştur", "📩 Şifremi Unuttum"]
        )
        with tab_login:
            _login_form()
        with tab_register:
            _register_form()
        with tab_reset:
            _reset_form()


def _login_form() -> None:
    with st.form("login_form", clear_on_submit=False, border=False):
        identifier = st.text_input("Kullanıcı Adı veya E-posta")
        password = st.text_input("Şifre", type="password")
        submitted = st.form_submit_button("Giriş Yap", width="stretch", type="primary")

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


def _register_form() -> None:
    with st.form("register_form", clear_on_submit=True, border=False):
        reg_username = st.text_input("Kullanıcı Adı (en az 3 karakter)")
        reg_email = st.text_input("E-posta Adresi")
        reg_password = st.text_input("Şifre (en az 6 karakter)", type="password")
        reg_password_2 = st.text_input("Şifre Tekrar", type="password")
        reg_submitted = st.form_submit_button("Profil Oluştur", width="stretch", type="primary")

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


def _reset_form() -> None:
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

    st.caption("2. Adım: 6 haneli kodu ve yeni şifreni girerek şifreni güncelle.")
    with st.form("reset_confirm_form", clear_on_submit=True, border=False):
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
