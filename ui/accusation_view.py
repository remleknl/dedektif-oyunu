"""
ui/accusation_view.py — Suçlama ekranı: teşhis sırası.

Bu ekran:
1. Şüphelileri boy çizgili bir teşhis sırasında sabıka fotoğraflarıyla gösterir,
2. Oyuncu bir şüpheli seçip "Suçla" butonuna basınca
     engine.session.finish_game() fonksiyonunu çağırır,
3. Sonucu kaydedip st.session_state.page = "end" ile bitiş ekranına geçer.

Oyuncu oyunun herhangi bir anında suçlama yapabilir; tek hakkı vardır.
"""

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from db import db  # noqa: E402 — şüphelileri veritabanından okumak için
from engine.session import finish_game  # noqa: E402 — suçlamayı sonuçlandıran engine fonksiyonu
from ui.theme import esc, mugshot_svg, raw_html  # noqa: E402

_CSS = """
<style>
.st-key-lineup {
    position: relative; padding: 26px 22px 18px 22px; border-radius: 14px;
    border: 1px solid rgba(212,175,55,0.3);
    background:
        repeating-linear-gradient(180deg, transparent 0 46px, rgba(255,255,255,0.07) 46px 48px),
        linear-gradient(180deg, #1b2029 0%, #0f1218 100%);
    box-shadow: inset 0 0 60px rgba(0,0,0,0.7), 0 20px 50px rgba(0,0,0,0.6);
}
div[class*="st-key-suspect_card_"] {
    position: relative;
    text-align: center;
    padding: 8px;
    border-radius: 10px;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    transition: transform .15s ease;
}
div[class*="st-key-suspect_card_"]:hover { transform: translateY(-3px); }
div[class*="st-key-suspect_card_sel_"] { background: rgba(197,48,48,0.12); box-shadow: 0 0 0 2px #e53e3e; }
.lineup-nm {
    font-family: 'Cinzel', serif;
    font-weight: 900;
    color: #f6e05e;
    font-size: 19px;
    margin-top: 8px;
    min-height: 2.6em;
    line-height: 1.3;
    display: flex;
    align-items: center;
    justify-content: center;
}
.lineup-alibi {
    font-size: 13px;
    color: #cbd5e0;
    line-height: 1.5;
    min-height: 105px;
    margin-top: 6px;
}
.lineup-alibi b { color: #d4af37; font-family: 'Special Elite', monospace; font-weight: 400; letter-spacing: 1.5px; }
.lineup-stamp { position: absolute; top: 38%; left: 50%; transform: translate(-50%, -50%) rotate(-12deg);
                color: #f56565; font-size: 17px !important; padding: 4px 10px !important;
                letter-spacing: 2px !important; white-space: nowrap !important;
                background: rgba(15,5,5,0.78); z-index: 2; }
.accuse-warn { text-align: center; margin: 18px 0 8px 0; font-family: 'Special Elite', monospace;
               color: #fc8181; letter-spacing: 1px; font-size: 15px; }
.st-key-accuse_btn button {
    background: linear-gradient(180deg, #e53e3e 0%, #9b2c2c 100%) !important; color: #fff !important;
    border: 1px solid #fc8181 !important; font-family: 'Cinzel', serif; font-size: 20px !important;
    letter-spacing: 4px; padding: 14px 0 !important; box-shadow: 0 10px 30px rgba(229,62,62,0.35) !important;
}
.st-key-accuse_btn button:disabled { filter: grayscale(0.8); opacity: .45; }
</style>
"""


# ── Ana ekran fonksiyonu ──────────────────────────────────────────────────────
def show_accusation():
    """Suçlama ekranını çizer."""
    st.markdown(_CSS, unsafe_allow_html=True)

    # Oturum yoksa suçlama yapılamaz (oyun başlamamış demektir).
    session_id = st.session_state.get("session_id")
    if session_id is None:
        st.warning("Aktif bir oyun oturumu yok. Önce oyunu başlatın.")
        return

    # Biten bir oyunda ikinci kez suçlama yapılmasın (sonucun üzerine yazılırdı).
    oturum = db.get_session(session_id)
    if oturum is None:
        st.warning("Oyun oturumu bulunamadı.")
        return
    if oturum["status"] != "active":
        st.info("Bu vaka için suçlama zaten yapıldı.")
        return

    if "accused_suspect_id" not in st.session_state:
        st.session_state.accused_suspect_id = None

    suspects = [dict(s) for s in db.get_all_suspects(oturum["scenario_key"])]
    if not suspects:
        st.warning("Veritabanında şüpheli bulunamadı.")
        return

    raw_html("""
        <div style="text-align:center; margin: 4px 0 14px 0">
            <div class="g-eyebrow">TEŞHİS ODASI</div>
            <div class="g-title" style="font-size:34px">Katil kim?</div>
            <div class="g-sub">Topladığın delilleri ve yakaladığın yalanları düşün. Sonra parmağını uzat.</div>
        </div>
    """)

    secilen_id = st.session_state.accused_suspect_id
    with st.container(key="lineup"):
        cols = st.columns(len(suspects), gap="large")
        for kolon, suspect in zip(cols, suspects):
            secili_mi = secilen_id == suspect["id"]
            with kolon, st.container(key=f"suspect_card_{'sel_' if secili_mi else ''}{suspect['id']}"):
                stamp = '<span class="stamp lineup-stamp stamp-slam">ŞÜPHELİ</span>' if secili_mi else ""
                raw_html(f"""
                        {stamp}
                        {mugshot_svg(suspect['name'], suspect['id'])}
                        <div class="lineup-nm">{esc(suspect['name'])}</div>
                        <div class="lineup-alibi"><b>ALİBİ</b><br>{esc(suspect['alibi'] or '—')}</div>
                    """)
                if st.button(
                    "✓ Seçildi" if secili_mi else "Seç",
                    key=f"sec_{suspect['id']}",
                    type="primary" if secili_mi else "secondary",
                    width="stretch",
                ):
                    st.session_state.accused_suspect_id = suspect["id"]
                    st.rerun()

    if secilen_id is None:
        st.markdown('<div class="accuse-warn">Suçlamak için teşhis sırasından bir şüpheli seç.</div>',
                    unsafe_allow_html=True)
    else:
        isim = next((s["name"] for s in suspects if s["id"] == secilen_id), "")
        st.markdown(
            f'<div class="accuse-warn">⚠️ Tek hakkın var. {esc(isim)} masumsa katil kaçar ve vaka kapanır.</div>',
            unsafe_allow_html=True,
        )

    _, c_btn, _ = st.columns([1, 1.4, 1])
    with c_btn:
        if st.button("Suçla", key="accuse_btn", type="primary", disabled=secilen_id is None, width="stretch"):
            try:
                kazandi = finish_game(session_id, secilen_id)
            except ValueError as hata:
                st.error(str(hata))
                return
            st.session_state.accusation_won = kazandi
            st.session_state.accusation_suspect_id = secilen_id
            st.session_state.accused_suspect_id = None
            st.session_state.page = "end"
            st.rerun()


# ── Tek başına test modu ──────────────────────────────────────────────────────
# `streamlit run ui/accusation_view.py` ile çalıştırınca burası devreye girer.
# app.py üzerinden import edildiğinde çalışmaz.
if __name__ == "__main__":
    from engine.session import start_game
    from ui.theme import apply_base_theme

    db.init_db(seed=False)
    st.set_page_config(page_title="Suçlama (test)", layout="wide")
    apply_base_theme()

    if st.session_state.get("page") == "end":
        st.success("Bitiş ekranına yönlendirildi (page = 'end').")
        st.write("Sonuç (kazandı mı?):", st.session_state.get("accusation_won"))
        if st.button("Testi sıfırla"):
            st.session_state.page = "game"
            st.session_state.session_id = None
            st.rerun()
    else:
        if st.session_state.get("session_id") is None:
            st.session_state.session_id = start_game("Test Oyuncusu")
        show_accusation()
