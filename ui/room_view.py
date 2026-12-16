import os
import sys
import base64

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
from db.db import (
    init_db,
    get_scenario_by_slug,
    get_rooms_by_scenario,
    get_clues_in_room,
    get_clue,
    collect_clue,
    get_collected_clue_ids,
)

ROOM_ICONS = {
    "Çalışma Odası (Olay Yeri)": "🖋️",
    "Mutfak": "☕",
    "Kütüphane": "📚",
}


@st.cache_data(show_spinner=False)
def get_cached_base64_file(bin_file: str) -> str:
    """Dosyayı diskten bir kez okuyup önbelleğe alır."""
    if bin_file and os.path.exists(bin_file):
        with open(bin_file, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""


def apply_detective_theme():
    """Genel noir dedektif tema stilleri, büyüteçler ve atmosferik popup tasarımı."""
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Courier+Prime:ital,wght@0,400;0,700;1,400&family=Inter:wght@400;500;600&display=swap');

        .stApp {
            background-color: #0b0e14;
            font-family: 'Inter', sans-serif;
            color: #e2e8f0;
        }

        /* Sidebar Çantası */
        [data-testid="stSidebar"] {
            background-color: rgba(22, 16, 12, 0.96) !important;
            border-right: 2px solid #d4af37 !important;
            box-shadow: 5px 0 15px rgba(0,0,0,0.7);
        }
        .sidebar-title {
            font-family: 'Cinzel', serif;
            color: #d4af37;
            font-size: 18px;
            font-weight: 700;
            text-align: center;
            border-bottom: 2px double rgba(212, 175, 55, 0.5);
            padding-bottom: 10px;
            margin-bottom: 12px;
        }
        .sidebar-item {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(212, 175, 55, 0.2);
            padding: 8px 12px;
            border-radius: 6px;
            margin-bottom: 8px;
            font-size: 13px;
        }

        /* Üst Banner */
        .case-header {
            background: linear-gradient(90deg, rgba(20, 24, 33, 0.95) 0%, rgba(30, 36, 48, 0.85) 100%);
            border: 1px solid rgba(212, 175, 55, 0.4);
            border-left: 6px solid #d4af37;
            border-radius: 10px;
            padding: 14px 20px;
            margin-bottom: 15px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.6);
        }
        .case-header-title {
            font-family: 'Cinzel', serif;
            font-size: 22px;
            font-weight: 700;
            color: #f6e05e;
            letter-spacing: 1.5px;
        }

        /* Sahne */
        .scene-container {
            position: relative;
            width: 100%;
            height: 520px;
            border-radius: 12px;
            border: 2px solid rgba(212, 175, 55, 0.4);
            box-shadow: 0 15px 35px rgba(0,0,0,0.8), inset 0 0 40px rgba(0,0,0,0.9);
            background-size: 100% 100%;
            background-position: center;
            background-repeat: no-repeat;
            margin-bottom: 25px;
            overflow: hidden;
        }

        /* Büyüteçler */
        .hotspot-anchor {
            position: absolute;
            width: 42px;
            height: 42px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;
            text-decoration: none !important;
            transform: translate(-50%, -50%);
            transition: transform 0.15s ease;
            z-index: 50;
            cursor: pointer;
        }
        .hotspot-anchor:hover {
            transform: translate(-50%, -50%) scale(1.3);
        }
        .hotspot-pending {
            background: radial-gradient(circle, #f6e05e 30%, #b78a28 90%);
            border: 2px solid #ffffff;
            box-shadow: 0 0 14px rgba(246, 224, 94, 0.9);
            animation: pulse-gold 1.8s infinite;
        }
        .hotspot-collected {
            background: radial-gradient(circle, #68d391 30%, #276749 90%);
            border: 2px solid #e2e8f0;
            box-shadow: 0 0 10px rgba(104, 211, 145, 0.8);
            opacity: 0.9;
        }
        @keyframes pulse-gold {
            0% { box-shadow: 0 0 0 0 rgba(246, 224, 94, 0.8); }
            70% { box-shadow: 0 0 0 16px rgba(246, 224, 94, 0); }
            100% { box-shadow: 0 0 0 0 rgba(246, 224, 94, 0); }
        }

        /* --- NOİR KRİMİNAL DOSYA POPUP STİLLERİ --- */
        div[data-testid="stDialog"] div[role="dialog"] {
            background: #141821 !important;
            border: 2px solid #d4af37 !important;
            border-radius: 12px !important;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.95), inset 0 0 20px rgba(0,0,0,0.8) !important;
            max-width: 860px !important;
            padding: 24px !important;
        }

        .evidence-photo-frame {
            background: #1a1e28;
            padding: 10px;
            border: 1px solid rgba(212, 175, 55, 0.4);
            border-radius: 8px;
            box-shadow: 0 12px 30px rgba(0,0,0,0.8);
            position: relative;
        }
        .evidence-stamp-photo {
            position: absolute;
            top: 18px;
            left: 18px;
            background: rgba(197, 48, 48, 0.85);
            color: #fff;
            font-family: 'Courier Prime', monospace;
            font-size: 10px;
            font-weight: bold;
            letter-spacing: 2px;
            padding: 3px 8px;
            border: 1px solid #ff8181;
            transform: rotate(-8deg);
            z-index: 5;
            box-shadow: 0 4px 10px rgba(0,0,0,0.5);
        }

        .evidence-file-card {
            background: #f4ede0;
            color: #2b2118;
            border-radius: 6px;
            padding: 24px 28px;
            border-left: 8px solid #8c2d19;
            box-shadow: 0 12px 30px rgba(0,0,0,0.7), inset 0 0 25px rgba(160, 130, 95, 0.25);
            font-family: 'Courier Prime', monospace;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }
        .evidence-header-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 2px dashed #8c2d19;
            padding-bottom: 8px;
            margin-bottom: 14px;
        }
        .evidence-ref-no {
            font-size: 11px;
            font-weight: bold;
            color: #8c2d19;
            letter-spacing: 2px;
        }
        .evidence-room-tag {
            font-size: 11px;
            font-weight: 700;
            color: #5a4634;
            letter-spacing: 1px;
        }
        .evidence-title {
            font-family: 'Cinzel', serif;
            font-size: 24px;
            font-weight: 800;
            color: #1a1510;
            margin-bottom: 12px;
            line-height: 1.2;
        }
        .evidence-body-text {
            font-size: 14.5px;
            line-height: 1.6;
            color: #2b2118;
            background: rgba(255, 255, 255, 0.4);
            padding: 12px 14px;
            border-radius: 4px;
            border: 1px solid rgba(140, 45, 25, 0.15);
            font-style: italic;
        }
        .evidence-classified-stamp {
            align-self: flex-end;
            margin-top: 14px;
            font-size: 12px;
            font-weight: bold;
            letter-spacing: 3px;
            color: #c53030;
            border: 2px solid #c53030;
            padding: 3px 10px;
            transform: rotate(-3deg);
            opacity: 0.85;
        }
        </style>
    """, unsafe_allow_html=True)


def _persist_clue_collection(session_id, clue_id: int) -> None:
    """Oturum veritabanına delil toplamayı yazar."""
    if session_id is not None:
        try:
            collect_clue(int(session_id), int(clue_id))
            return
        except (TypeError, ValueError):
            pass
    st.session_state.setdefault("local_collected_clues", set()).add(int(clue_id))


def _load_collected_ids(session_id) -> set[int]:
    """Oturum için toplanmış delil id kümesini döndürür."""
    if session_id is not None:
        try:
            return get_collected_clue_ids(int(session_id))
        except (TypeError, ValueError):
            pass
    return set(st.session_state.get("local_collected_clues", set()))


@st.dialog("🔎 OLAY YERİ DELİL DOSYASI", width="large")
def show_clue_investigation(clue: dict, room_name: str, session_id):
    """Genişletilmiş, sinematik kriminal rapor pop-up'ı."""
    assets_dir = os.path.join(os.path.dirname(__file__), "..", "assets")
    clue_img_path = os.path.join(assets_dir, clue.get("image_path") or "")

    col_img, col_info = st.columns([1.5, 1.8], gap="large")

    with col_img:
        img_base64 = get_cached_base64_file(clue_img_path)
        if img_base64:
            st.markdown(f"""
                <div class="evidence-photo-frame">
                    <div class="evidence-stamp-photo">KRİMİNAL KAYIT</div>
                    <img src="data:image/jpeg;base64,{img_base64}" 
                         style="width: 100%; height: 320px; object-fit: cover; border-radius: 4px; display: block;">
                </div>
            """, unsafe_allow_html=True)
        else:
            st.info("🔎 Görsel hazırlanıyor...")

    with col_info:
        st.markdown(f"""
            <div class="evidence-file-card">
                <div>
                    <div class="evidence-header-top">
                        <span class="evidence-ref-no">📁 {clue.get('ref_code') or f"DELİL #{clue['id']}"}</span>
                        <span class="evidence-room-tag">📍 {room_name.upper()}</span>
                    </div>
                    <div class="evidence-title">{clue['name']}</div>
                    <div class="evidence-body-text">
                        "{clue.get('description', '')}"
                    </div>
                </div>
                <div class="evidence-classified-stamp">DEDEKTİF NOTU ALINDI</div>
            </div>
        """, unsafe_allow_html=True)

    st.write("")
    already_collected = int(clue["id"]) in _load_collected_ids(session_id)
    c1, c2, c3 = st.columns([1, 1.3, 1.4])
    with c1:
        if st.button("❌ Kapat", width="stretch"):
            st.query_params.clear()
            st.rerun()
        st.caption("Delili almadan olay yerine dön.")

    with c2:
        if already_collected:
            st.button("✓ Zaten Çantanda", width="stretch", disabled=True)
            st.caption("Bu delili daha önce topladın.")
        else:
            if st.button("💼 Çantaya Koy", width="stretch"):
                _persist_clue_collection(session_id, clue["id"])
                st.toast(f"'{clue['name']}' çantana kaldırıldı!", icon="💼")
                st.query_params.clear()
                st.rerun()
            st.caption("Delili sakla, odaları gezmeye devam et.")

    with c3:
        label = "🗣️ Sorguda Kullan" if already_collected else "🗣️ Çantaya Koy ve Sorgula"
        if st.button(label, type="primary", width="stretch"):
            _persist_clue_collection(session_id, clue["id"])
            st.session_state.active_suspect_clue = clue
            st.session_state.goto_tab = "🗣️ Sorgu Odası"
            st.toast(f"'{clue['name']}' sorgu masasına alındı!", icon="⚖️")
            st.query_params.clear()
            st.rerun()
        st.caption("Sorgu Odası'na geç; bu delil yüzleştirmede hazır seçili gelir.")


def render_sidebar(scenario: dict, rooms: list[dict], current_room: dict, collected_ids: set[int]):
    """Sol menüdeki çanta, menü dönüşü ve ses kontrolü."""
    st.sidebar.markdown('<div class="sidebar-title">💼 DEDEKTİF ÇANTASI</div>', unsafe_allow_html=True)
    st.sidebar.caption(f"📁 **Vaka:** {scenario['title']} ({scenario['level']})")

    if st.sidebar.button("⬅️ Ana Menüye Dön", width="stretch"):
        st.session_state.page = "home"
        st.session_state.session_id = None
        st.query_params.clear()
        st.rerun()

    st.session_state.setdefault("audio_enabled", True)
    st.session_state.setdefault("active_suspect_clue", None)

    assets_dir = os.path.join(os.path.dirname(__file__), "..", "assets")
    audio_on = st.sidebar.toggle("📻 Olay Yeri Ambiyansı", value=st.session_state.audio_enabled)
    if audio_on != st.session_state.audio_enabled:
        st.session_state.audio_enabled = audio_on
        st.rerun()

    sound_file = current_room.get("ambient_path") or "fireplace_ambient.mp3"
    sound_path = os.path.join(assets_dir, sound_file)

    if os.path.exists(sound_path):
        if st.session_state.audio_enabled:
            st.sidebar.caption(f"🎶 *{current_room['name']} havası çalıyor...*")
            audio_base64 = get_cached_base64_file(sound_path)
            target_volume = float(current_room.get("volume") or 0.0005)

            audio_player_html = f"""
            <audio id="ambient-player" src="data:audio/mp3;base64,{audio_base64}" autoplay loop style="display:none;"></audio>
            <script>
                var player = document.getElementById("ambient-player");
                if (player) {{
                    player.volume = {target_volume};
                    var promise = player.play();
                    if (promise !== undefined) {{
                        promise.catch(function() {{
                            document.addEventListener('click', function() {{
                                player.play();
                            }}, {{ once: true }});
                        }});
                    }}
                }}
            </script>
            """
            st.sidebar.markdown(audio_player_html, unsafe_allow_html=True)
        else:
            st.sidebar.caption("🔇 *Ambiyans kapatıldı.*")

    st.sidebar.markdown("---")

    collected_entries = []
    total_clues_count = 0
    for r in rooms:
        r_clues = [dict(c) for c in get_clues_in_room(r["id"])]
        total_clues_count += len(r_clues)
        for c in r_clues:
            if int(c["id"]) in collected_ids:
                collected_entries.append((c, r["name"]))

    collected_count = len(collected_entries)
    st.sidebar.markdown(f"**Toplanan Deliller ({collected_count} / {total_clues_count})**")
    progress = collected_count / total_clues_count if total_clues_count > 0 else 0
    st.sidebar.progress(progress)

    if st.session_state.active_suspect_clue:
        st.sidebar.success(f"🎯 **Sorgu Masasında:**\n\n*{st.session_state.active_suspect_clue['name']}*")

    st.sidebar.markdown("---")
    if not collected_entries:
        st.sidebar.info("💼 Çantanız henüz boş. Odalardaki şüpheli nesneleri inceleyip toplayın.")
    else:
        for clue, room_name in collected_entries:
            st.sidebar.markdown(f"""
                <div class="sidebar-item">
                    <strong>📜 {clue['name']}</strong><br>
                    <small>📍 {room_name}</small>
                </div>
            """, unsafe_allow_html=True)


def render_case_sidebar(session_id, scenario_key: str) -> None:
    """Dedektif çantası yan menüsü; oyunun her bölümünde gösterilir.

    Ambiyans, Olay Yeri'nde en son seçilen odanın sesini çalar.
    """
    apply_detective_theme()
    sc_row = get_scenario_by_slug(scenario_key)
    rooms = [dict(r) for r in get_rooms_by_scenario(scenario_key)]
    if not sc_row or not rooms:
        return
    selected = st.session_state.get("room_id_selector")
    current_room = next((r for r in rooms if r["id"] == selected), rooms[0])
    render_sidebar(dict(sc_row), rooms, current_room, _load_collected_ids(session_id))


def render_interactive_scene(bg_image_name: str, clues: list[dict], collected_ids: set[int]):
    """Görsel sahnesini ve üzerindeki büyüteçleri çizer."""
    assets_dir = os.path.join(os.path.dirname(__file__), "..", "assets")
    target_path = os.path.join(assets_dir, bg_image_name or "")

    bin_str = get_cached_base64_file(target_path)
    bg_style = (
        f"background-image: url('data:image/jpeg;base64,{bin_str}');"
        if bin_str
        else "background-color: #1a202c;"
    )

    # Tam sayfa yenilemesinden sonra girişin korunması için jeton bağlantıya eklenir
    token = st.session_state.get("auth_token")
    token_param = f"&t={token}" if token else ""

    markers_html = ""
    for clue in clues:
        is_col = int(clue["id"]) in collected_ids
        status_class = "hotspot-collected" if is_col else "hotspot-pending"
        icon = "✓" if is_col else "🔍"
        tooltip = f"{clue['name']} (İncelendi)" if is_col else f"İncele: {clue['name']}"

        markers_html += f"""
        <a class="hotspot-anchor {status_class}" 
           href="?clue_id={clue['id']}{token_param}" 
           target="_self"
           style="top: {clue['pos_top']}%; left: {clue['pos_left']}%;" 
           title="{tooltip}">
            {icon}
        </a>
        """

    st.markdown(f"""
        <div class="scene-container" style="{bg_style}">
            {markers_html}
        </div>
    """, unsafe_allow_html=True)


def render_room_view(session_id, scenario_id: str = "easy_karaca"):
    apply_detective_theme()

    sc_row = get_scenario_by_slug(scenario_id)
    if not sc_row:
        st.error(f"Senaryo bulunamadı: {scenario_id}")
        return
    scenario = dict(sc_row)

    rooms = [dict(r) for r in get_rooms_by_scenario(scenario_id)]
    if not rooms:
        st.warning("Bu senaryoya ait oda kaydı bulunamadı.")
        return

    room_by_id = {r["id"]: r for r in rooms}
    room_ids = [r["id"] for r in rooms]

    raw_clue_id = st.query_params.get("clue_id")
    target_clue = None
    target_room_id = None

    if raw_clue_id:
        try:
            clue_id_int = int(raw_clue_id)
            clue_row = get_clue(clue_id_int)
            if clue_row and clue_row["room_id"] in room_by_id:
                target_clue = dict(clue_row)
                target_room_id = int(clue_row["room_id"])
        except (TypeError, ValueError):
            pass

    if "room_id_selector" not in st.session_state or st.session_state["room_id_selector"] not in room_ids:
        st.session_state["room_id_selector"] = room_ids[0]

    if target_room_id and st.session_state["room_id_selector"] != target_room_id:
        st.session_state["room_id_selector"] = target_room_id

    c_nav, c_info = st.columns([1.25, 2.25])
    with c_nav:
        selected_room_id = st.selectbox(
            "İncelenecek Mekanı Seçin:",
            room_ids,
            key="room_id_selector",
            format_func=lambda rid: f"{ROOM_ICONS.get(room_by_id[rid]['name'], '🚪')} {room_by_id[rid]['name']}",
        )

    current_room = room_by_id[selected_room_id]
    with c_info:
        st.markdown(f"""
            <div style="background: rgba(18, 22, 30, 0.88); border-left: 4px solid #d4af37; padding: 10px 16px; border-radius: 6px; font-size: 13px;">
                <strong>📍 Olay Yeri Gözlemi:</strong> {current_room['description']}
            </div>
        """, unsafe_allow_html=True)

    collected_ids = _load_collected_ids(session_id)

    st.markdown(f"""
        <div class="case-header">
            <div class="case-header-title">🕵️ {scenario['title'].upper()} — {current_room['name'].upper()}</div>
            <div style="font-size: 13px; color: #a0aec0;">Seviye: <strong>{scenario['level']}</strong> • Odadaki sarı büyüteçlere tıklayarak şüpheli nesneleri bizzat inceleyin.</div>
        </div>
    """, unsafe_allow_html=True)

    clues = [dict(c) for c in get_clues_in_room(selected_room_id)]
    render_interactive_scene(current_room.get("image_path") or "", clues, collected_ids)

    if target_clue and target_room_id:
        show_clue_investigation(target_clue, room_by_id[target_room_id]["name"], session_id)


if __name__ == "__main__":
    st.set_page_config(page_title="Dedektif Vaka Sahası", page_icon="🕵️", layout="wide")
    init_db(seed=False)
    render_room_view(session_id=None, scenario_id="easy_karaca")