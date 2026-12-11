from pathlib import Path
import streamlit as st

# Proje kök klasörü (ui/start_view.py -> iki üst klasör dedektif-oyunu olur)
BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"

# Hikaye adları, açıklamalar ve görseller netleştikçe sadece burayı güncellemen yeterli.
# cover_image kısmına örneğin "assets/vaka1.png" yazabilirsin; dosya yoksa otomatik kapak kutusu görünür.
STORIES = [
    {
        "id": "story_1",
        "title": "1. Hikaye (Taslak)",
        "subtitle": "Gizem Dosyası #01",
        "description": "Hikaye özeti daha sonra eklenecek. Şimdilik üç kart düzenini test etmek için yer tutucu metin.",
        "cover_image": None,  # Örn: "assets/story_1.png"
        "has_saved_progress": False,  # İleride kayıtlı ilerleme kontrolüne bağlanabilir
    },
    {
        "id": "story_2",
        "title": "2. Hikaye (Taslak)",
        "subtitle": "Gizem Dosyası #02",
        "description": "İkinci senaryo açıklaması buraya gelecek. Kapak görseli eklendiğinde kartta otomatik görünür.",
        "cover_image": None,  # Örn: "assets/story_2.png"
        "has_saved_progress": False,
    },
    {
        "id": "story_3",
        "title": "3. Hikaye (Taslak)",
        "subtitle": "Gizem Dosyası #03",
        "description": "Üçüncü senaryo açıklaması buraya gelecek. Kart yapısını ve buton akışını buradan inceleyebilirsin.",
        "cover_image": None,  # Örn: "assets/story_3.png"
        "has_saved_progress": False,
    },
]


def _render_cover(story: dict):
    """Görsel varsa kapak resmini gösterir, yoksa şık bir yer tutucu kapak alanı çizer."""
    image_rel_path = story.get("cover_image")

    if image_rel_path:
        image_path = BASE_DIR / image_rel_path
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


def render_start_screen():
    """Başlatma ekranını çizer ve oyuncu seçerse (player_name, story_id) döndürür."""
    if "selected_story_id" not in st.session_state:
        st.session_state.selected_story_id = STORIES[0]["id"]

    st.title("Dedektif Oyunu")
    st.caption("Başlamak istediğin hikayeyi seç ve oyuncu adını gir.")

    player_name = st.text_input(
        "Dedektif / Oyuncu Adı",
        placeholder="Adını yaz...",
        key="start_player_name",
    )

    st.markdown("### Hikayeler")
    cols = st.columns(3)

    for col, story in zip(cols, STORIES):
        is_selected = st.session_state.selected_story_id == story["id"]
        with col:
            with st.container(border=True):
                st.caption(story["subtitle"])
                _render_cover(story)
                st.subheader(story["title"])
                st.write(story["description"])

                button_label = "Seçildi ✓" if is_selected else "Hikayeyi Seç"
                if st.button(
                    button_label,
                    key=f"select_{story['id']}",
                    use_container_width=True,
                    type="primary" if is_selected else "secondary",
                ):
                    st.session_state.selected_story_id = story["id"]
                    st.rerun()

    selected_story = next(
        (s for s in STORIES if s["id"] == st.session_state.selected_story_id),
        STORIES[0],
    )

    st.divider()
    st.write(f"**Seçili Hikaye:** {selected_story['title']}")

    col_start, col_continue = st.columns([1, 1])

    with col_start:
        if st.button(
            "Oyunu Başlat",
            type="primary",
            disabled=not player_name.strip(),
            use_container_width=True,
        ):
            st.session_state["selected_story"] = selected_story["id"]
            return player_name.strip(), selected_story["id"]

    with col_continue:
        if st.button(
            "Kaldığın Yerden Devam Et",
            disabled=(not player_name.strip()) or (not selected_story.get("has_saved_progress", False)),
            help="Kayıtlı ilerleme sistemi bağlandığında aktifleşecek.",
            use_container_width=True,
        ):
            st.session_state["selected_story"] = selected_story["id"]
            return player_name.strip(), selected_story["id"]

    return None, None


if __name__ == "__main__":
    st.set_page_config(page_title="Başlatma Ekranı - Önizleme", layout="wide")
    name, chosen_story = render_start_screen()
    if name and chosen_story:
        st.success(f"Başlatılıyor -> Oyuncu: {name} | Hikaye: {chosen_story}")
