"""Açılış ekranı: kayan senaryo vitrini, atmosfer ve dedektif girişi (giriş / kayıt / şifre sıfırlama)."""
from __future__ import annotations

import streamlit as st

from db.auth import (
    RESET_CODE_SENT_MSG,
    create_reset_code,
    issue_login_token,
    login_user,
    register_user,
    reset_password_with_code,
)
from db.db import get_connection, get_scenarios
from ui.theme import BRASS, asset_b64, esc, level_color, raw_html


def _build_carousel_css(slide_count: int, seconds_per_slide: int = 5) -> str:
    total_duration = max(slide_count, 1) * seconds_per_slide

    if slide_count <= 1:
        anim_css = ".hero-slide-0 { opacity: 1; transform: scale(1); }"
    else:
        step = 100.0 / slide_count
        fade = min(step * 0.18, 6.0)
        keyframes = f"""
        @keyframes heroSlideShow {{
            0% {{ opacity: 0; transform: scale(1.03); }}
            {fade:.2f}% {{ opacity: 1; transform: scale(1); }}
            {step:.2f}% {{ opacity: 1; transform: scale(1); }}
            {min(step + fade, 100.0):.2f}% {{ opacity: 0; transform: scale(1); }}
            100% {{ opacity: 0; transform: scale(1); }}
        }}
        """
        delays = "\n".join(
            f".hero-slide-{i} {{ animation: heroSlideShow {total_duration}s infinite {i * seconds_per_slide}s; }}"
            for i in range(slide_count)
        )
        anim_css = keyframes + "\n" + delays

    return f"""
<style>
.title-hero {{
    position: relative;
    overflow: hidden;
    border-radius: 16px;
    margin-bottom: 26px;
    min-height: 365px;
    border: 1px solid rgba(212,175,55,0.35);
    box-shadow: 0 30px 70px rgba(0,0,0,0.8);
    background: #0d1017;
}}
.hero-slide {{
    position: absolute;
    inset: 0;
    opacity: 0;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    padding: 76px 40px 36px 40px;
    background-size: cover;
    background-position: center 40%;
    transition: opacity 0.6s ease;
}}
.title-hero:hover .hero-slide {{
    animation-play-state: paused;
}}
.hero-slide::before {{
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(
        180deg,
        rgba(10,12,16,0.22) 0%,
        rgba(10,12,16,0.70) 52%,
        rgba(10,12,16,0.97) 100%
    );
}}
.hero-slide > * {{
    position: relative;
    z-index: 2;
}}
.hero-top-bar {{
    position: absolute;
    top: 20px;
    left: 40px;
    right: 40px;
    z-index: 3;
    display: flex;
    align-items: center;
    justify-content: space-between;
    pointer-events: none;
}}
.hero-brand-pill {{
    font-family: 'Cinzel', serif;
    font-weight: 800;
    font-size: 13px;
    letter-spacing: 3px;
    color: #f6e05e;
    background: rgba(10,12,16,0.72);
    border: 1px solid rgba(212,175,55,0.45);
    padding: 5px 14px;
    border-radius: 999px;
}}
.hero-case-pill {{
    font-family: 'Special Elite', monospace;
    font-size: 12px;
    letter-spacing: 2px;
    color: #e2e8f0;
    background: rgba(10,12,16,0.72);
    border: 1px solid rgba(255,255,255,0.16);
    padding: 5px 12px;
    border-radius: 999px;
}}
.title-logo {{
    font-size: 48px;
    line-height: 1.12;
    margin-top: 8px;
}}
.title-tag {{
    font-family: 'Special Elite', monospace;
    color: #e2e8f0;
    font-size: 16px;
    letter-spacing: 0.5px;
    margin-top: 10px;
    max-width: 820px;
    line-height: 1.5;
    opacity: .94;
}}
.hero-meta-row {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 4px;
}}
.hero-lvl {{
    font-weight: 800;
    letter-spacing: 2px;
    font-size: 11px;
    padding: 3px 10px;
    border-radius: 999px;
    border: 1px solid currentColor;
    background: rgba(10,12,16,0.65);
    line-height: 1.2;
}}
.hero-dots {{
    position: absolute;
    bottom: 16px;
    right: 36px;
    z-index: 3;
    display: flex;
    gap: 8px;
}}
.hero-dot {{
    width: 24px;
    height: 4px;
    border-radius: 999px;
    background: rgba(212,175,55,0.3);
}}
.hero-dot.active {{
    background: #f6e05e;
}}
.badge-card {{ text-align: center; padding: 6px 0 2px 0; }}
.badge-card .g-eyebrow {{ font-size: 12px; }}
{anim_css}
</style>
"""


def _load_preview_slides() -> list[dict]:
    """Veritabanındaki senaryolardan önizleme slaytlarını hazırlar."""
    rows = [dict(r) for r in get_scenarios()][:3]
    if not rows:
        return [
            {
                "title": "DEDEKTİF",
                "summary": "Gerçek, yalanların arasında saklı. Delilleri topla, yalanı yakala, katili bul.",
                "level": "KOLAY",
                "is_ready": 1,
                "cover_image": "room_calisma.jpg",
            }
        ]

    for idx, row in enumerate(rows):
        # İlk senaryoda kapak görseli boşsa varsayılan çalışma odası görselini kullan
        if idx == 0 and not row.get("cover_image"):
            row["cover_image"] = "room_calisma.jpg"
    return rows


def render_title_screen() -> None:
    slides = _load_preview_slides()
    st.markdown(_build_carousel_css(len(slides), seconds_per_slide=5), unsafe_allow_html=True)

    slides_html = []
    for idx, sc in enumerate(slides):
        bg = asset_b64(sc.get("cover_image") or "")
        if bg:
            bg_style = f"background-image: url('data:image/jpeg;base64,{bg}');"
        else:
            bg_style = (
                "background-image: repeating-linear-gradient(45deg, #12161f 0 18px, #191e2b 18px 36px);"
            )

        lvl = esc(sc.get("level") or "KOLAY")
        lvl_clr = level_color(sc.get("level") or "KOLAY")
        is_ready = bool(sc.get("is_ready"))
        eyebrow = "DOSYA AÇIK · SORUŞTURMAYA HAZIR" if is_ready else "MÜHÜRLÜ DOSYA · ÇOK YAKINDA"
        dots_html = "".join(
            f'<span class="hero-dot {"active" if d == idx else ""}"></span>'
            for d in range(len(slides))
        )

        slides_html.append(f"""
            <div class="hero-slide hero-slide-{idx}" style="{bg_style}">
                <div class="hero-top-bar">
                    <span class="hero-brand-pill">🕵️ DEDEKTİF · VAKA ARŞİVİ</span>
                    <span class="hero-case-pill">DOSYA #{idx + 1:02d} / {len(slides):02d}</span>
                </div>
                <div class="hero-meta-row">
                    <span class="hero-lvl" style="color:{lvl_clr}">{lvl}</span>
                    <span class="g-eyebrow">{eyebrow}</span>
                </div>
                <div class="g-title title-logo">{esc(sc.get('title') or 'DEDEKTİF')}</div>
                <div class="title-tag">{esc(sc.get('summary') or '')}</div>
                <div class="hero-dots">{dots_html}</div>
            </div>
        """)

    raw_html(f"""
        <div class="title-hero" title="Duraklatmak için üzerine gelin">
            {''.join(slides_html)}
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
        reg_password = st.text_input("Şifre (en az 8 karakter, büyük/küçük harf ve rakam)", type="password")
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


def _send_reset_code() -> None:
    """1. adım: girilen e-postaya doğrulama kodu gönderir (buton geri çağrısı)."""
    email = st.session_state.get("reset_email_input", "").strip()
    if not email:
        st.session_state.reset_flash = ("error", "Lütfen kayıtlı e-posta adresini gir.")
        return
    with get_connection() as conn:
        code, msg = create_reset_code(conn, email)
    if msg != RESET_CODE_SENT_MSG and not code:
        # Kod oluşturuldu ama e-posta gönderilemedi (ör. SMTP ayarı yok).
        st.session_state.reset_flash = ("error", msg)
        return
    st.session_state.reset_email = email
    st.session_state.reset_debug_code = code  # yalnızca ALLOW_DEBUG_RESET_CODE açıkken dolu
    # Deneme modunda e-posta gitmese de 2. adıma geçilir; kod ekranda gösterilir.
    st.session_state.reset_flash = None if msg == RESET_CODE_SENT_MSG else ("error", msg)


def _change_reset_email() -> None:
    for key in ("reset_email", "reset_debug_code", "reset_flash"):
        st.session_state.pop(key, None)


def _confirm_reset() -> None:
    """2. adım: kodu ve yeni şifreyi doğrular (form geri çağrısı)."""
    code = st.session_state.get("reset_code_input", "").strip()
    new_pw = st.session_state.get("reset_new_pw", "")
    if new_pw != st.session_state.get("reset_new_pw_2", ""):
        st.session_state.reset_flash = ("error", "Yeni şifreler birbiriyle eşleşmiyor.")
        return
    with get_connection() as conn:
        ok, msg = reset_password_with_code(conn, st.session_state.reset_email, code, new_pw)
    if ok:
        _change_reset_email()
        st.session_state.reset_flash = ("success", msg + " Artık 🔑 Giriş Yap sekmesinden girebilirsin.")
    else:
        st.session_state.reset_flash = ("error", msg)


def _reset_form() -> None:
    flash = st.session_state.pop("reset_flash", None)
    email = st.session_state.get("reset_email")

    if not email:
        st.caption("1. Adım: Kayıtlı e-posta adresini gir, sana 6 haneli bir doğrulama kodu gönderelim.")
        st.text_input("E-posta Adresin", key="reset_email_input")
        st.button("6 Haneli Doğrulama Kodu Gönder", width="stretch", on_click=_send_reset_code)
    else:
        st.caption("2. Adım: E-postana gelen 6 haneli kodu ve yeni şifreni gir.")
        st.info(
            f"Kayıtlıysa **{email}** adresine bir kod gönderdik (10 dakika geçerli). "
            "Gelen kutunda yoksa istenmeyen klasörüne de bak."
        )
        debug_code = st.session_state.get("reset_debug_code")
        if debug_code:
            st.warning(f"Geliştirici modu: doğrulama kodu **{debug_code}**")
        with st.form("reset_confirm_form", clear_on_submit=True, border=False):
            st.text_input("6 Haneli Kod", max_chars=6, key="reset_code_input")
            st.text_input(
                "Yeni Şifre (en az 8 karakter, büyük/küçük harf ve rakam)",
                type="password",
                key="reset_new_pw",
            )
            st.text_input("Yeni Şifre Tekrar", type="password", key="reset_new_pw_2")
            st.form_submit_button("Şifreyi Güncelle", width="stretch", on_click=_confirm_reset)
        st.button("↩ Farklı e-posta kullan / kodu yeniden iste", on_click=_change_reset_email)

    if flash:
        kind, text = flash
        (st.success if kind == "success" else st.error)(text)
