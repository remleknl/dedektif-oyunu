"""Vaka arşivi: oyuncunun vaka seçtiği ana menü.

Vakalar veritabanındaki `scenarios` tablosundan okunur (db/seed.sql). Yeni vaka eklemek için
seed.sql'e satır ekleyip is_ready = 1 yapman yeterli; cover_image assets/ klasöründe yoksa
dosya kartında kapak yerine mühürlü bir zarf görünür.
"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from db.auth import has_active_session  # noqa: E402
from db.db import get_connection, get_scenarios  # noqa: E402
from ui.theme import asset_b64, esc, level_color, raw_html  # noqa: E402

_CSS = """
<style>
.archive-head { display: flex; align-items: flex-end; justify-content: space-between; margin: 0 0 12px 0; }
.archive-head .g-title { font-size: 32px; }
.folder {
    position: relative;
    margin-top: 14px;
    margin-bottom: 10px;
    border-radius: 4px 12px 12px 12px;
    background: linear-gradient(180deg, #2a2218 0%, #1c1711 100%);
    border: 1px solid rgba(212,175,55,0.30);
    box-shadow: 0 18px 40px rgba(0,0,0,0.6);
    transition: transform .18s ease, border-color .18s ease;
    display: flex;
    flex-direction: column;
    height: 430px;
}
.folder:hover { transform: translateY(-4px) rotate(-0.3deg); border-color: rgba(246,224,94,0.7); }
.folder.selected { border-color: #f6e05e; box-shadow: 0 0 0 2px rgba(246,224,94,0.35), 0 18px 40px rgba(0,0,0,0.6); }
.folder-tab {
    position: absolute; top: -17px; left: 0; padding: 2px 14px 0 14px; height: 18px;
    background: #2a2218; border: 1px solid rgba(212,175,55,0.30); border-bottom: none;
    border-radius: 8px 8px 0 0; font-family: 'Special Elite', monospace; font-size: 11px;
    color: #d4af37; letter-spacing: 2px;
}
.folder-cover {
    position: relative; height: 150px; min-height: 150px; margin: 8px 8px 0 8px; border-radius: 6px;
    background-size: cover; background-position: center; overflow: hidden;
    filter: saturate(0.85);
}
.folder-cover::after { content: ""; position: absolute; inset: 0;
    background: linear-gradient(180deg, rgba(0,0,0,0) 40%, rgba(10,12,16,0.85) 100%); }
.folder-cover.sealed {
    background: repeating-linear-gradient(45deg, #1a1510 0 14px, #211a12 14px 28px);
    display: flex; align-items: center; justify-content: center;
}
.folder-cover .stamp { position: absolute; z-index: 2; font-size: 20px; }
.folder-body {
    padding: 12px 14px 14px 14px;
    display: flex;
    flex-direction: column;
    flex: 1;
}
.folder-title {
    font-family: 'Cinzel', serif; font-weight: 800; color: #f6e05e;
    font-size: 17px; line-height: 1.25; min-height: 44px;
}
.folder-sum {
    font-family: 'Special Elite', monospace; color: #cbd5e0;
    font-size: 12.5px; line-height: 1.45; margin-top: 6px; flex: 1;
}
.folder-meta {
    display: flex; gap: 8px; align-items: center; margin-top: 10px;
    font-size: 11.5px; color: #a0aec0;
}
.lvl { font-weight: 800; letter-spacing: 2px; font-size: 10.5px; padding: 2px 10px; border-radius: 999px;
       border: 1px solid currentColor; }
.selected-bar {
    margin-top: 14px;
    margin-bottom: 10px;
    padding: 12px 18px;
}
.selected-bar .g-eyebrow { font-size: 11px; }
.selected-bar .sel-title { font-family: 'Cinzel', serif; font-size: 19px; color: #f6e05e; font-weight: 800; }
</style>
"""


def _cover_html(story: dict) -> str:
    color = level_color(story["level"])
    if not story["is_ready"]:
        return (
            '<div class="folder-cover sealed">'
            '<span class="stamp" style="color:#fc8181">MÜHÜRLÜ</span></div>'
        )
    b64 = asset_b64(story.get("cover_image") or "")
    if b64:
        stamp = '<span class="stamp" style="color:#f6e05e; right:14px; bottom:14px">DEVAM EDİYOR</span>' \
            if story["has_saved_progress"] else ""
        return (
            f'<div class="folder-cover" style="background-image:url(\'data:image/jpeg;base64,{b64}\')">'
            f'{stamp}</div>'
        )
    return f'<div class="folder-cover sealed"><span class="stamp" style="color:{color}">GİZLİ</span></div>'


def _load_stories(user_id: int) -> list[dict]:
    """Senaryoları okur ve her birine kullanıcının kayıtlı ilerlemesi olup olmadığını ekler."""
    stories = [dict(row) for row in get_scenarios()]
    with get_connection() as conn:
        for story in stories:
            story["has_saved_progress"] = has_active_session(conn, user_id, story["slug"])
    return stories


def render_start_screen(user_id: int) -> tuple[str | None, bool]:
    """
    Vaka arşivini çizer.

    Oyuncu bir butona basarsa (scenario_slug, force_restart) döner:
    - "Oyunu Başlat" / "Oyunu Baştan Başlat" → (slug, True)   vakayı sıfırdan başlatır
    - "Kaldığın Yerden Devam Et"             → (slug, False)  kayıtlı oturuma döner
    Hiçbir şey seçilmediyse (None, False) döner.
    """
    st.markdown(_CSS, unsafe_allow_html=True)
    stories = _load_stories(user_id)
    if not stories:
        st.warning("Veritabanında kayıtlı vaka bulunamadı.")
        return None, False

    ready_slugs = [s["slug"] for s in stories if s["is_ready"]]
    if st.session_state.get("selected_story_id") not in ready_slugs:
        st.session_state.selected_story_id = ready_slugs[0] if ready_slugs else None

    raw_html("""
        <div class="archive-head">
            <div>
                <div class="g-eyebrow">EMNİYET MÜDÜRLÜĞÜ · CİNAYET BÜROSU</div>
                <div class="g-title">VAKA ARŞİVİ</div>
            </div>
            <div class="g-sub">Bir dosya seç. Her vaka bir öncekinden daha karanlık.</div>
        </div>
    """)

    cols = st.columns(3, gap="large")
    for idx, (col, story) in enumerate(zip(cols, stories[:3]), start=1):
        is_selected = st.session_state.selected_story_id == story["slug"]
        color = level_color(story["level"])
        with col:
            progress = "💾 Kayıtlı ilerleme var" if story["has_saved_progress"] else (
                "🔒 Henüz açılmadı" if not story["is_ready"] else "📂 Yeni dosya")
            raw_html(f"""
                <div class="folder {'selected' if is_selected else ''}">
                    <div class="folder-tab">DOSYA #{idx:02d}</div>
                    {_cover_html(story)}
                    <div class="folder-body">
                        <div class="folder-title">{esc(story['title'])}</div>
                        <div class="folder-sum">{esc(story['summary'])}</div>
                        <div class="folder-meta">
                            <span class="lvl" style="color:{color}">{esc(story['level'])}</span>
                            <span>{progress}</span>
                        </div>
                    </div>
                </div>
            """)

            if not story["is_ready"]:
                st.button("🔒 Yakında", key=f"select_{story['slug']}", disabled=True, width="stretch")
                continue
            if st.button(
                "✓ Dosya Masada" if is_selected else "Dosyayı Aç",
                key=f"select_{story['slug']}",
                width="stretch",
                disabled=is_selected,
            ):
                st.session_state.selected_story_id = story["slug"]
                st.rerun()

    selected_story = next(
        (s for s in stories if s["slug"] == st.session_state.selected_story_id), None
    )
    if selected_story is None:
        return None, False

    raw_html(f"""
        <div class="g-panel selected-bar">
            <div class="g-eyebrow">MASADAKİ DOSYA</div>
            <div class="sel-title">{esc(selected_story['title'])}</div>
        </div>
    """)

    col_start, col_continue = st.columns(2, gap="medium")
    with col_continue:
        if st.button(
            "Kaldığın Yerden Devam Et",
            disabled=not selected_story["has_saved_progress"],
            help="Bu vakada kayıtlı ilerlemen varsa aktifleşir.",
            width="stretch",
            type="primary" if selected_story["has_saved_progress"] else "secondary",
        ):
            return selected_story["slug"], False
    with col_start:
        start_label = "Oyunu Baştan Başlat" if selected_story["has_saved_progress"] else "Oyunu Başlat"
        if st.button(
            start_label,
            width="stretch",
            type="secondary" if selected_story["has_saved_progress"] else "primary",
        ):
            return selected_story["slug"], True

    return None, False


if __name__ == "__main__":
    from db.db import init_db
    from ui.theme import apply_base_theme

    st.set_page_config(page_title="Vaka Arşivi - Önizleme", layout="wide")
    apply_base_theme()
    init_db(seed=True)
    chosen_story, restart = render_start_screen(user_id=0)
    if chosen_story:
        st.success(f"Başlatılıyor -> Vaka: {chosen_story} | Sıfırdan: {restart}")
