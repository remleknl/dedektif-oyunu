"""Olay Yeri: mekân seçimi, büyüteçli sahne, delil incelemesi ve dedektif çantası (envanter).

Büyüteçler sahnenin üzerine CSS ile yerleştirilmiş Streamlit düğmeleridir: tıklayınca sayfa
yenilenmez, kaydırma konumu korunur. Eski ?clue_id=... bağlantıları da hâlâ delil penceresini açar.
"""
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st

from db.db import (
    collect_clue,
    get_clue,
    get_clues_in_room,
    get_collected_clue_ids,
    get_rooms_by_scenario,
    get_scenario_by_slug,
    init_db,
)
from ui.theme import asset_b64, asset_path, esc, raw_html

ROOM_ICONS = {
    "Çalışma Odası (Olay Yeri)": "🖋️",
    "Mutfak": "☕",
    "Kütüphane": "📚",
}

_CSS = """
<style>
/* ── Mekân kartları ── */
div[class*="st-key-loc_"] {
    background: linear-gradient(180deg, #171c27 0%, #10141c 100%);
    border: 1px solid rgba(212,175,55,0.22);
    border-radius: 12px;
    padding: 8px 8px 10px 8px;
    height: 100%;
    transition: border-color .15s ease, transform .15s ease;
}
div[class*="st-key-loc_"]:hover { border-color: rgba(212,175,55,0.6); transform: translateY(-2px); }
div[class*="st-key-loc_"] img { border-radius: 8px; height: 92px; object-fit: cover; filter: brightness(0.62) saturate(0.8); }
div[class*="st-key-loc_cur_"] { border-color: #f6e05e; box-shadow: 0 0 0 1px rgba(246,224,94,0.4), 0 10px 24px rgba(0,0,0,0.5); }
div[class*="st-key-loc_cur_"] img { filter: none; }
.loc-name {
    font-family: 'Cinzel', serif;
    font-weight: 800;
    color: #f6e05e;
    font-size: 14.5px;
    margin-top: 6px;
    min-height: 2.6em;
    line-height: 1.3;
    display: flex;
    align-items: center;
}
.loc-meta { font-size: 12px; color: #a0aec0; }
.loc-meta .done { color: #68d391; }

/* ── Sahne ── */
/* Sahne, anahtarlı bir Streamlit konteyneri (.st-key-scene); görseli ayrıca basılan <style> verir. */
.st-key-scene {
    position: relative; width: 100%; aspect-ratio: 16 / 9; margin-top: 14px; gap: 0;
    background-color: #1a202c; background-size: cover; background-position: center;
    border-radius: 14px; overflow: hidden;
    border: 1px solid rgba(212,175,55,0.45); box-shadow: 0 30px 70px rgba(0,0,0,0.85);
}
/* Başlık / açıklama katmanı tüm sahneyi kaplar, tıklamaları büyüteçlere bırakır. */
.st-key-scene [data-testid="stElementContainer"]:has(.scene-overlay) {
    position: absolute; inset: 0; margin: 0; pointer-events: none; z-index: 1;
}
.scene-overlay { position: absolute; inset: 0; }
.scene-overlay::before { content: ""; position: absolute; inset: 0;
    background: radial-gradient(ellipse at center, rgba(0,0,0,0) 45%, rgba(0,0,0,0.65) 100%); }
.scene-top { position: absolute; left: 0; right: 0; top: 0; padding: 18px 24px 40px 24px;
    background: linear-gradient(180deg, rgba(10,12,16,0.9) 0%, rgba(10,12,16,0) 100%); }
.scene-top .g-title { font-size: 28px; }
.scene-bottom { position: absolute; left: 0; right: 0; bottom: 0; padding: 40px 24px 16px 24px;
    font-family: 'Special Elite', monospace; color: #e2e8f0; font-size: 15px;
    background: linear-gradient(0deg, rgba(10,12,16,0.92) 0%, rgba(10,12,16,0) 100%); }
/* Büyüteç düğmeleri: konumlarını render_interactive_scene'in bastığı <style> verir. */
.st-key-scene div[class*="st-key-hs_"] {
    position: absolute; transform: translate(-50%, -50%); width: 54px !important; z-index: 3;
}
div[class*="st-key-hs_"] button {
    width: 54px; height: 54px; min-height: 54px; padding: 0; border-radius: 50%;
    font-size: 24px; line-height: 1; transition: transform .15s ease;
}
div[class*="st-key-hs_"] button:hover { transform: scale(1.18); }
div[class*="st-key-hs_"] button p { font-size: inherit; }
@keyframes hs-pulse {
    0%   { box-shadow: 0 0 0 0 rgba(246,224,94,0.75), inset 0 0 14px rgba(246,224,94,0.5); }
    70%  { box-shadow: 0 0 0 18px rgba(246,224,94,0), inset 0 0 14px rgba(246,224,94,0.5); }
    100% { box-shadow: 0 0 0 0 rgba(246,224,94,0), inset 0 0 14px rgba(246,224,94,0.5); }
}
div[class*="st-key-hs_p_"] button {
    background: rgba(20,16,8,0.55); border: 2px solid #f6e05e; animation: hs-pulse 1.8s infinite;
}
div[class*="st-key-hs_f_"] button {
    background: rgba(20,40,28,0.75); border: 2px solid #68d391; color: #9ae6b4; font-size: 20px; opacity: .8;
}

/* ── Dedektif çantası (envanter) ── */
.st-key-inventory {
    margin-top: 16px;
    padding: 14px 14px 18px 14px;
    border-radius: 12px;
    height: auto;
    min-height: fit-content;
    background: linear-gradient(180deg, #241c13 0%, #19130d 100%);
    border: 1px solid rgba(212,175,55,0.3);
    box-shadow: inset 0 2px 14px rgba(0,0,0,0.6);
}
.inv-title {
    font-family: 'Cinzel', serif;
    font-weight: 800;
    color: #d4af37;
    letter-spacing: 2px;
    font-size: 14px;
    margin-bottom: 8px;
}
.st-key-inventory img {
    border-radius: 6px;
    height: 74px;
    object-fit: cover;
    border: 1px solid rgba(212,175,55,0.5);
}
.inv-name {
    font-size: 11px;
    color: #e2e8f0;
    text-align: center;
    line-height: 1.3;
    margin-top: 6px;
    padding-bottom: 4px;
    word-wrap: break-word;
    overflow-wrap: break-word;
}
.inv-empty {
    height: 74px;
    border-radius: 6px;
    border: 1px dashed rgba(212,175,55,0.25);
    display: flex;
    align-items: center;
    justify-content: center;
    color: rgba(212,175,55,0.35);
    font-family: 'Cinzel', serif;
    font-size: 26px;
    background: rgba(0,0,0,0.25);
}

/* ── Delil penceresi ── */
.polaroid { background: #f5f1e6; padding: 12px 12px 44px 12px; transform: rotate(-2.5deg);
            box-shadow: 0 18px 40px rgba(0,0,0,0.7); position: relative; }
.polaroid img { width: 100%; height: 330px; object-fit: cover; display: block; }
.polaroid .cap { position: absolute; bottom: 12px; left: 0; right: 0; text-align: center;
                 font-family: 'Special Elite', monospace; color: #2b2118; font-size: 15px; }
.evidence-tag { position: relative; padding: 22px 24px; min-height: 330px; }
.evidence-tag .ref { font-size: 13px; letter-spacing: 3px; color: #7a5c2e; }
.evidence-tag .room { font-size: 12px; color: #7a5c2e; margin-top: 2px; }
.evidence-tag .nm { font-family: 'Cinzel', serif; font-weight: 900; font-size: 24px; color: #2b2118; margin: 12px 0 10px 0; }
.evidence-tag .ds { font-size: 16px; line-height: 1.7; color: #2b2118; }
.evidence-tag .stamp { position: absolute; right: 18px; bottom: 18px; color: #b83232; font-size: 15px; }
.evidence-tag::before { content: ""; position: absolute; top: -8px; left: 22px; width: 16px; height: 16px;
                        border-radius: 50%; background: #0a0c10; box-shadow: 0 0 0 4px #b8a27a; }
</style>
"""


def apply_room_theme() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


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


@st.dialog("DELİL İNCELEMESİ", width="large")
def show_clue_investigation(clue: dict, room_name: str, session_id):
    """Polaroid fotoğraf ve kriminal etiketle delil incelemesi."""
    col_img, col_info = st.columns([1.3, 1.6], gap="large")

    with col_img:
        img_b64 = asset_b64(clue.get("image_path") or "")
        if img_b64:
            raw_html(f"""
                <div class="polaroid">
                    <img src="data:image/jpeg;base64,{img_b64}">
                    <div class="cap">{esc(clue['name'])}</div>
                </div>
            """)
        else:
            st.info("🔎 Görsel hazırlanıyor...")

    with col_info:
        raw_html(f"""
            <div class="g-paper evidence-tag">
                <div class="ref">{esc(clue.get('ref_code') or f"DELİL #{clue['id']}")}</div>
                <div class="room">📍 {esc(room_name)}</div>
                <div class="nm">{esc(clue['name'])}</div>
                <div class="ds">{esc(clue.get('description', ''))}</div>
                <span class="stamp">İNCELENDİ</span>
            </div>
        """)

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
            st.caption("Delili sakla, mekânları gezmeye devam et.")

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


def _render_location_cards(rooms: list[dict], current_id: int, clues_by_room: dict, collected: set[int]) -> None:
    """Mekân seçimi: görselli kartlar; her kartta bulunan/toplam delil sayısı."""
    cols = st.columns(len(rooms))
    for col, room in zip(cols, rooms):
        is_cur = room["id"] == current_id
        r_clues = clues_by_room.get(room["id"], [])
        found = sum(1 for c in r_clues if c["id"] in collected)
        done = bool(r_clues) and found == len(r_clues)
        icon = ROOM_ICONS.get(room["name"], "🚪")
        with col, st.container(key=f"loc_{'cur_' if is_cur else ''}{room['id']}"):
            img = asset_path(room.get("image_path") or "")
            if img:
                st.image(img, width="stretch")
            raw_html(f"""
                    <div class="loc-name">{icon} {esc(room['name'])}</div>
                    <div class="loc-meta"><span class="{'done' if done else ''}">
                        🔍 {found}/{len(r_clues)} delil{' · tamamlandı' if done else ''}</span></div>
                """)
            if is_cur:
                st.button("📍 Buradasın", key=f"room_go_{room['id']}", width="stretch", disabled=True)
            elif st.button("Git ➜", key=f"room_go_{room['id']}", width="stretch"):
                st.session_state.room_id_selector = room["id"]
                st.rerun()


def _open_clue(clue_id: int) -> None:
    """Büyüteç geri çağrısı: delil penceresini bir sonraki çizimde açtırır."""
    st.session_state.open_clue_id = int(clue_id)


def render_interactive_scene(room: dict, clues: list[dict], collected_ids: set[int]) -> None:
    """Sahne görseli, üzerindeki büyüteçler, oda adı ve gözlem notu."""
    bin_str = asset_b64(room.get("image_path") or "")
    rules = []
    if bin_str:
        rules.append(f".st-key-scene {{ background-image: url('data:image/jpeg;base64,{bin_str}'); }}")
    for clue in clues:
        prefix = "hs_f_" if int(clue["id"]) in collected_ids else "hs_p_"
        top, left = int(clue["pos_top"]), int(clue["pos_left"])
        rules.append(f".st-key-scene .st-key-{prefix}{int(clue['id'])} {{ top: {top}%; left: {left}%; }}")
    st.markdown("<style>" + "\n".join(rules) + "</style>", unsafe_allow_html=True)

    remaining = sum(1 for c in clues if int(c["id"]) not in collected_ids)
    status = "İNCELENECEK BİR ŞEY KALMADI" if not remaining else f"{remaining} ŞÜPHELİ NESNE VAR"
    with st.container(key="scene"):
        raw_html(f"""
            <div class="scene-overlay fade-up">
                <div class="scene-top">
                    <div class="g-eyebrow">MEKÂN · {esc(status)}</div>
                    <div class="g-title">{esc(room['name'])}</div>
                </div>
                <div class="scene-bottom">📍 {esc(room['description'])}</div>
            </div>
        """)
        for clue in clues:
            found = int(clue["id"]) in collected_ids
            st.button(
                "✓" if found else "🔍",
                key=f"{'hs_f_' if found else 'hs_p_'}{int(clue['id'])}",
                help=f"{clue['name']} (incelendi)" if found else "İncele",
                on_click=_open_clue,
                args=(int(clue["id"]),),
            )


def render_inventory(rooms: list[dict], clues_by_room: dict, collected: set[int]) -> None:
    """Dedektif çantası: toplanan deliller görselleriyle, kalanlar boş yuva olarak."""
    all_clues = [c for r in rooms for c in clues_by_room.get(r["id"], [])]
    if not all_clues:
        return
    found = sum(1 for c in all_clues if c["id"] in collected)
    with st.container(key="inventory"):
        st.markdown(f'<div class="inv-title">💼 DEDEKTİF ÇANTASI · {found}/{len(all_clues)}</div>',
                    unsafe_allow_html=True)
        cols = st.columns(len(all_clues))
        for col, clue in zip(cols, all_clues):
            with col:
                img = asset_path(clue.get("image_path") or "")
                if clue["id"] in collected and img:
                    st.image(img, width="stretch")
                    st.markdown(f'<div class="inv-name">{esc(clue["name"])}</div>', unsafe_allow_html=True)
                elif clue["id"] in collected:
                    st.markdown(f'<div class="inv-empty">📜</div><div class="inv-name">{esc(clue["name"])}</div>',
                                unsafe_allow_html=True)
                else:
                    st.markdown('<div class="inv-empty">?</div><div class="inv-name">&nbsp;</div>',
                                unsafe_allow_html=True)


def render_room_view(session_id, scenario_id: str = "easy_karaca"):
    apply_room_theme()

    sc_row = get_scenario_by_slug(scenario_id)
    if not sc_row:
        st.error(f"Senaryo bulunamadı: {scenario_id}")
        return

    rooms = [dict(r) for r in get_rooms_by_scenario(scenario_id)]
    if not rooms:
        st.warning("Bu senaryoya ait oda kaydı bulunamadı.")
        return

    room_by_id = {r["id"]: r for r in rooms}

    # Büyüteç düğmesine basıldıysa (ya da eski ?clue_id= bağlantısıyla gelindiyse) delili ve odasını bul.
    # Anahtar hemen silinir: pencere ✕ ile kapatılırsa sonraki çizimde yeniden açılmasın.
    target_clue = None
    raw_clue_id = st.session_state.pop("open_clue_id", None) or st.query_params.get("clue_id")
    if raw_clue_id:
        try:
            clue_row = get_clue(int(raw_clue_id))
            if clue_row and clue_row["room_id"] in room_by_id:
                target_clue = dict(clue_row)
                st.session_state["room_id_selector"] = int(clue_row["room_id"])
        except (TypeError, ValueError):
            pass

    if st.session_state.get("room_id_selector") not in room_by_id:
        st.session_state["room_id_selector"] = rooms[0]["id"]
    current_room = room_by_id[st.session_state["room_id_selector"]]

    clues_by_room = {r["id"]: [dict(c) for c in get_clues_in_room(r["id"])] for r in rooms}
    collected_ids = _load_collected_ids(session_id)

    _render_location_cards(rooms, current_room["id"], clues_by_room, collected_ids)
    render_interactive_scene(current_room, clues_by_room[current_room["id"]], collected_ids)
    render_inventory(rooms, clues_by_room, collected_ids)

    if target_clue:
        show_clue_investigation(target_clue, room_by_id[target_clue["room_id"]]["name"], session_id)


if __name__ == "__main__":
    from ui.theme import apply_base_theme

    st.set_page_config(page_title="Dedektif Vaka Sahası", page_icon="🕵️", layout="wide")
    apply_base_theme()
    init_db(seed=False)
    render_room_view(session_id=None, scenario_id="easy_karaca")
