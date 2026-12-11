from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

# Proje kök klasörü (ui/start_view.py -> iki üst klasör dedektif-oyunu olur)
BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from db.auth import has_active_session
from db.db import get_connection, get_scenarios

# Hikayeler artık veritabanındaki `scenarios` tablosundan okunur (db/seed.sql).
# Yeni vaka eklemek için seed.sql'e satır ekleyip is_ready = 1 yapman yeterli;
# cover_image assets/ klasöründe yoksa otomatik kapak kutusu görünür.

LEVEL_BADGES = {
    "KOLAY": "🟢 KOLAY",
    "ORTA": "🟠 ORTA",
    "ZOR": "🔴 ZOR",
}


def _render_cover(story: dict):
    """Görsel varsa kapak resmini gösterir, yoksa şık bir yer tutucu kapak alanı çizer."""
    image_name = story.get("cover_image")

    if image_name:
        image_path = ASSETS_DIR / image_name
        if image_path.exists():
            st.image(str(image_path), use_container_width=True)
            return

    # Görsel henüz eklenmemişse yer tutucu kapak alanı
    st.markdown(
        f"""
        <div style="
            border: 1px dashed rgba(250, 250, 250, 0.35);
            border-radius: 10px;
            padding: 36px 16px;
            text-align: center;
            margin-bottom: 12px;
            background-color: rgba(255, 255, 255, 0.03);
        ">
            <div style="font-size: 12px; opacity: 0.7; margin-bottom: 6px;">KAPAK GÖRSELİ ALANI</div>
            <div style="font-size: 18px; font-weight: 600;">{story["title"]}</div>
            <div style="font-size: 12px; opacity: 0.65; margin-top: 6px;">Görsel eklendiğinde burada görünür</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _load_stories(user_id: int) -> list[dict]:
    """Senaryoları okur ve her birine kullanıcının kayıtlı ilerlemesi olup olmadığını ekler."""
    stories = [dict(row) for row in get_scenarios()]
    with get_connection() as conn:
        for story in stories:
            story["has_saved_progress"] = has_active_session(conn, user_id, story["slug"])
    return stories


def render_start_screen(user_id: int) -> tuple[str | None, bool]:
    """
    Vaka seçim ekranını çizer.

    Oyuncu bir butona basarsa (scenario_slug, force_restart) döner:
      - "Oyunu Başlat"             → (slug, True)   vakayı sıfırdan başlatır
      - "Kaldığın Yerden Devam Et" → (slug, False)  kayıtlı oturuma döner
    Hiçbir şey seçilmediyse (None, False) döner.
    """
    stories = _load_stories(user_id)
    if not stories:
        st.warning("Veritabanında kayıtlı vaka bulunamadı.")
        return None, False

    ready_slugs = [s["slug"] for s in stories if s["is_ready"]]
    if st.session_state.get("selected_story_id") not in ready_slugs:
        st.session_state.selected_story_id = ready_slugs[0] if ready_slugs else None

    st.caption("Başlamak istediğin vakayı seç.")
    st.markdown("### Vakalar")
    cols = st.columns(3)

    for col, story in zip(cols, stories[:3]):
        is_selected = st.session_state.selected_story_id == story["slug"]
        with col:
            with st.container(border=True):
                st.caption(LEVEL_BADGES.get(story["level"], story["level"]))
                _render_cover(story)
                st.subheader(story["title"])
                st.write(story["summary"])
                if story["has_saved_progress"]:
                    st.caption("💾 Kayıtlı ilerleme var")

                if not story["is_ready"]:
                    st.button(
                        "🔒 Yakında",
                        key=f"select_{story['slug']}",
                        disabled=True,
                        use_container_width=True,
                    )
                    continue

                button_label = "Seçildi ✓" if is_selected else "Vakayı Seç"
                if st.button(
                    button_label,
                    key=f"select_{story['slug']}",
                    use_container_width=True,
                    type="primary" if is_selected else "secondary",
                ):
                    st.session_state.selected_story_id = story["slug"]
                    st.rerun()

    selected_story = next(
        (s for s in stories if s["slug"] == st.session_state.selected_story_id),
        None,
    )
    if selected_story is None:
        return None, False

    st.divider()
    st.write(f"**Seçili Vaka:** {selected_story['title']}")

    col_start, col_continue = st.columns([1, 1])

    with col_start:
        start_label = "Oyunu Baştan Başlat" if selected_story["has_saved_progress"] else "Oyunu Başlat"
        if st.button(start_label, type="primary", use_container_width=True):
            return selected_story["slug"], True

    with col_continue:
        if st.button(
            "Kaldığın Yerden Devam Et",
            disabled=not selected_story["has_saved_progress"],
            help="Bu vakada kayıtlı ilerlemen varsa aktifleşir.",
            use_container_width=True,
        ):
            return selected_story["slug"], False

    return None, False


if __name__ == "__main__":
    from db.db import init_db

    st.set_page_config(page_title="Başlatma Ekranı - Önizleme", layout="wide")
    init_db(seed=True)
    chosen_story, restart = render_start_screen(user_id=0)
    if chosen_story:
        st.success(f"Başlatılıyor -> Vaka: {chosen_story} | Sıfırdan: {restart}")
