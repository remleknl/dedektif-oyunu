import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
from db.auth import (
    create_reset_code,
    get_or_create_user_session,
    login_user,
    register_user,
    reset_password_with_code,
)
from db.db import get_connection


def render_auth_screen():
    """Kullanıcı Girişi, Profil Oluşturma ve 6 Haneli Kodla Şifre Sıfırlama Ekranı."""
    st.markdown(
        """
        <style>
        .auth-box {
            background: rgba(20, 24, 33, 0.94);
            border: 1px solid rgba(212, 175, 55, 0.45);
            border-left: 6px solid #d4af37;
            border-radius: 10px;
            padding: 20px 24px;
            margin-bottom: 18px;
        }
        .auth-title {
            font-family: 'Cinzel', serif;
            color: #f6e05e;
            font-size: 24px;
            font-weight: 700;
            margin-bottom: 6px;
        }
        .auth-sub {
            color: #cbd5e1;
            font-size: 14px;
        }
        </style>
        <div class="auth-box">
            <div class="auth-title">🕵️ DEDEKTİF PROFİL GİRİŞİ</div>
            <div class="auth-sub">
                Kayıtlı profilinle giriş yaparak vakalarda <strong>kaldığın yerden devam et</strong>,
                yeni dedektif profili oluştur veya doğrulama koduyla şifreni sıfırla.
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
                st.session_state["current_user"] = user
                st.success(f"Hoş geldin, {user['username']}! Devam etmek için vaka seçebilirsin.")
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
        st.caption("1. Adım: E-posta adresini girip 6 haneli doğrulama kodu oluştur.")
        reset_email = st.text_input("Kayıtlı E-posta Adresin", key="reset_email_input")

        if st.button("6 Haneli Doğrulama Kodu Gönder", use_container_width=True):
            with get_connection() as conn:
                code, msg = create_reset_code(conn, reset_email)
            if code:
                st.session_state["last_reset_code"] = code
                st.success(msg)
                st.info(f"Yerel test / geliştirme doğrulama kodun: **{code}** (10 dakika geçerli)")
            else:
                st.error(msg)

        if st.session_state.get("last_reset_code"):
            st.caption(f"Son üretilen kod: `{st.session_state['last_reset_code']}`")

        st.markdown("---")
        st.caption("2. Adım: Gelen 6 haneli kodu ve yeni şifreni girerek şifreni güncelle.")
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


def start_or_resume_for_current_user(scenario_key: str) -> tuple[int | None, bool]:
    """Giriş yapmış kullanıcı için senaryoda kaldığı oturumu getirir veya yeni oturum başlatır."""
    user = st.session_state.get("current_user")
    if not user:
        return None, False

    with get_connection() as conn:
        return get_or_create_user_session(
            conn=conn,
            user_id=int(user["id"]),
            player_name=user["username"],
            scenario_key=scenario_key,
        )