"""Oyun kabuğu: tam ekran vaka brifingi, üst gösterge (HUD), bölüm menüsü ve ambiyans sesi.

Her senaryoda çalışır; metinler veritabanındaki senaryo ve şüpheli kayıtlarından gelir.
"""
from __future__ import annotations

import streamlit as st

from db.db import (
    get_caught_contradiction_ids,
    get_connection,
    get_rooms_by_scenario,
    get_scenario_by_slug,
)
from engine.clue_engine import get_collected_clues
from engine.contradiction import get_caught_contradictions
from engine.interrogation import get_suspects
from ui.theme import asset_b64, asset_path, esc, level_color, mugshot_svg, raw_html

STEPS = [
    ("🔎", "Olay Yerini İncele",
     "Mekânları gez, sahnedeki parlayan büyüteçlere tıkla ve delilleri çantana koy."),
    ("🗣️", "Şüphelileri Sorgula",
     "İfadeleri dinle. Bazı ifadeler ancak ilgili delili bulunca ortaya çıkar."),
    ("⚡", "Yalanı Yakala",
     "Şüpheli bir ifadeye doğru delili sun. Çelişiyorsa yalan yakalanır."),
    ("⚖️", "Katili Suçla",
     "Emin olduğunda suçla. Tek hakkın var: yanlış kişi, kaybedilen vaka."),
]

_CSS = """
<style>
/* ── Brifing: masadaki gizli dosya ── */
.dossier { position: relative; padding: 34px 40px 30px 40px; transform: rotate(-0.4deg); }
.dossier .stamp { position: absolute; top: 26px; right: 34px; color: #b83232; font-size: 22px; }
.dossier-eyebrow { letter-spacing: 4px; font-size: 13px; color: #7a5c2e; }
.dossier-title { font-family: 'Cinzel', serif; font-weight: 900; font-size: 36px; color: #2b2118;
                 margin: 8px 0 14px 0; line-height: 1.15; }
.dossier-sum { font-size: 18px; line-height: 1.7; color: #2b2118; }
.dossier-photo { background: #f5f1e6; padding: 10px 10px 34px 10px; transform: rotate(3deg);
                 box-shadow: 0 14px 30px rgba(0,0,0,0.6); position: relative; }
.dossier-photo img { width: 100%; display: block; filter: sepia(0.35) contrast(1.05); }
.dossier-photo .cap { position: absolute; bottom: 8px; left: 0; right: 0; text-align: center;
                      font-family: 'Special Elite', monospace; color: #2b2118; font-size: 13px; }
.dossier-photo::before { content: ""; position: absolute; top: -14px; left: 46%; width: 22px; height: 44px;
                         border: 3px solid #9aa3ad; border-radius: 12px; border-bottom-color: transparent; }
.suspect-tile { text-align: center; }
.suspect-tile .nm { font-family: 'Cinzel', serif; font-weight: 800; color: #f6e05e; font-size: 16px; margin-top: 8px; }
.suspect-tile .ds { color: #cbd5e0; font-size: 13px; line-height: 1.5; margin-top: 4px; }
.step-card { height: 100%; min-height: 150px; }
.step-card .n { font-family: 'Special Elite', monospace; color: #d4af37; letter-spacing: 3px; font-size: 12px; }
.step-card .ic { font-size: 30px; }
.step-card .hd { font-family: 'Cinzel', serif; font-weight: 800; color: #f6e05e; font-size: 16px; margin: 4px 0 6px 0; }
.step-card .tx { color: #cbd5e0; font-size: 13.5px; line-height: 1.5; }

/* ── Üst gösterge (HUD) ── */
.st-key-hud {
    background: linear-gradient(180deg, rgba(22,27,38,0.97) 0%, rgba(14,17,24,0.97) 100%);
    border: 1px solid rgba(212,175,55,0.35);
    border-radius: 12px;
    padding: 14px 18px 14px 18px;
    box-shadow: 0 14px 34px rgba(0,0,0,0.55);
    overflow: visible;
}
.hud-row { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; }
.hud-case { font-family: 'Cinzel', serif; font-weight: 800; color: #f6e05e; font-size: 17px; letter-spacing: 1px; }
.hud-lvl { font-size: 10px; font-weight: 800; letter-spacing: 2px; border: 1px solid currentColor;
           border-radius: 999px; padding: 1px 8px; }
.hud-meter { display: flex; align-items: center; gap: 8px; font-size: 13px; color: #e2e8f0; }
.hud-bar { width: 90px; height: 7px; background: #262c3a; border-radius: 999px; overflow: hidden; }
.hud-bar > i { display: block; height: 100%; background: linear-gradient(90deg, #a98622, #f6e05e); }
.hud-bar.red > i { background: linear-gradient(90deg, #9b2c2c, #fc8181); }
.hud-obj {
    margin-top: 8px;
    padding-bottom: 2px;
    font-size: 13.5px;
    line-height: 1.5;
    color: #cbd5e0;
    word-wrap: break-word;
    overflow-wrap: break-word;
}
.hud-obj b { color: #f6e05e; font-family: 'Special Elite', monospace; letter-spacing: 2px; font-weight: 400; }
.st-key-ambient { display: none; }

/* ── Bölüm menüsü: oyun sekmeleri (yalnızca game_tab) ── */
.st-key-game_tab { margin-top: 12px; }
.st-key-game_tab div[role="radiogroup"] { gap: 10px; flex-wrap: wrap; }
.st-key-game_tab div[role="radiogroup"] > label {
    position: relative; flex: 1 1 0; justify-content: center; min-width: 150px;
    background: linear-gradient(180deg, #1b2130 0%, #121620 100%);
    border: 1px solid rgba(212,175,55,0.28); border-bottom: 3px solid rgba(212,175,55,0.28);
    border-radius: 10px; padding: 12px 18px; margin: 0; transition: all .15s ease;
}
.st-key-game_tab div[role="radiogroup"] > label > div:first-child { display: none; }
.st-key-game_tab div[role="radiogroup"] > label p {
    font-family: 'Cinzel', serif; font-size: 16px; font-weight: 800; letter-spacing: 1px; }
.st-key-game_tab div[role="radiogroup"] > label:hover { border-color: #d4af37; transform: translateY(-2px); }
.st-key-game_tab div[role="radiogroup"] > label:has(input:checked) {
    background: linear-gradient(180deg, #e2c35a 0%, #d4af37 50%, #a98622 100%);
    border-color: #f6e05e; box-shadow: 0 6px 20px rgba(212,175,55,0.35);
}
.st-key-game_tab div[role="radiogroup"] > label:has(input:checked) p { color: #14100a; }
@keyframes next-pulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(212,175,55,0.55); }
    50%      { box-shadow: 0 0 0 8px rgba(212,175,55,0); }
}
</style>
"""


def apply_game_theme() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def _brief_key(session_id) -> str:
    return f"brief_seen_{session_id}"


def brief_needed(session_id) -> bool:
    """Brifing ekranı gösterilmeli mi?

    Yeni vakada evet. Devam edilen vakada (delil toplanmışsa) ya da büyüteç
    bağlantısıyla gelinen tam sayfa yenilemesinde (?clue_id=) hayır.
    'Brifing' butonu bayrağı False yaparak ekranı yeniden açar.
    """
    key = _brief_key(session_id)
    if key not in st.session_state:
        already_playing = bool(st.query_params.get("clue_id")) or (
            bool(session_id) and len(get_collected_clues(session_id)) > 0
        )
        st.session_state[key] = already_playing
    return not st.session_state[key]


def _scenario_totals(scenario_key: str) -> tuple[int, int]:
    """Senaryodaki toplam delil ve çelişki sayısı."""
    with get_connection() as conn:
        clues = conn.execute(
            """SELECT COUNT(*) FROM clues c JOIN rooms r ON r.id = c.room_id
               WHERE r.scenario_key = ?""",
            (scenario_key,),
        ).fetchone()[0]
        contradictions = conn.execute(
            """SELECT COUNT(*) FROM contradictions ct
               JOIN statements s ON s.id = ct.statement_id
               JOIN suspects su ON su.id = s.suspect_id
               WHERE su.scenario_key = ?""",
            (scenario_key,),
        ).fetchone()[0]
    return clues, contradictions


def go_home() -> None:
    st.session_state.page = "home"
    st.session_state.session_id = None
    st.query_params.clear()
    st.rerun()


def render_brief_screen(session_id, scenario_key: str) -> None:
    """Oyun alanından önce gelen tam ekran vaka dosyası."""
    apply_game_theme()
    scenario = get_scenario_by_slug(scenario_key)
    title = esc(scenario["title"]) if scenario else "Vaka"
    level = esc(scenario["level"]) if scenario else ""
    summary = esc(scenario["summary"]) if scenario else ""
    cover = asset_b64(scenario["cover_image"]) if scenario else ""

    c_doc, c_photo = st.columns([2.3, 1], gap="large", vertical_alignment="center")
    with c_doc:
        raw_html(f"""
            <div class="g-paper dossier fade-up">
                <span class="stamp">GİZLİ</span>
                <div class="dossier-eyebrow">CİNAYET BÜROSU · VAKA DOSYASI · SEVİYE: {level}</div>
                <div class="dossier-title">{title}</div>
                <div class="dossier-sum">{summary}</div>
            </div>
        """)
    with c_photo:
        if cover:
            cap_map = {
                "easy_karaca": "olay yeri · gece 23.40",
                "medium_vaka": "olay yeri · gece 21.45",
                "hard_vaka": "olay yeri · gece 00.15",
            }
            cap_text = cap_map.get(scenario_key, "olay yeri")
            raw_html(f"""
                <div class="dossier-photo fade-up">
                    <img src="data:image/jpeg;base64,{cover}">
                    <div class="cap">{cap_text}</div>
                </div>
            """)

    suspects = [dict(s) for s in get_suspects(scenario_key)]
    if suspects:
        st.markdown(
            f'<div class="g-section">ŞÜPHELİLER · GÖREVİN {len(suspects)} KİŞİDEN KATİLİ BULMAK</div>',
            unsafe_allow_html=True,
        )
        cols = st.columns(len(suspects) + 2)
        for col, s in zip(cols[1:-1], suspects):
            with col:
                raw_html(f"""
                    <div class="suspect-tile fade-up">
                        {mugshot_svg(s['name'], s['id'])}
                        <div class="nm">{esc(s['name'])}</div>
                        <div class="ds">{esc(s['description'])}</div>
                    </div>
                """)

    st.markdown('<div class="g-section">NASIL OYNANIR</div>', unsafe_allow_html=True)
    for i, (col, (icon, head, text)) in enumerate(zip(st.columns(len(STEPS)), STEPS), start=1):
        with col:
            raw_html(f"""
                <div class="g-panel step-card">
                    <div class="n">ADIM {i}</div>
                    <div class="ic">{icon}</div>
                    <div class="hd">{head}</div>
                    <div class="tx">{text}</div>
                </div>
            """)

    st.write("")
    c_back, _, c_start = st.columns([1, 2, 1.4])
    with c_back:
        if st.button("⬅️ Vaka Arşivi", width="stretch", key="brief_back"):
            go_home()
    with c_start:
        if st.button("🔍 Soruşturmaya Başla", type="primary", width="stretch", key="brief_ok"):
            st.session_state[_brief_key(session_id)] = True
            st.rerun()


# Yönlendirmenin seviyeye göre gücü:
#   KOLAY: elinde yakalanabilecek bir yalan varsa bunu söyler (tam rehberlik)
#   ORTA : yalnızca genel aşamayı söyler (delil topla → sorgula → suçla)
#   ZOR  : yönlendirme yok, yalnızca sayaçlar
GUIDANCE_BY_LEVEL = {"KOLAY": "full", "ORTA": "phase", "ZOR": "none"}


def guidance_mode(scenario_key: str) -> str:
    scenario = get_scenario_by_slug(scenario_key)
    level = (scenario["level"] if scenario else "KOLAY") or "KOLAY"
    return GUIDANCE_BY_LEVEL.get(level.upper(), "full")


def next_step(session_id, scenario_key: str, mode: str = "full") -> tuple[str, str]:
    """Oyuncunun şimdi gitmesi gereken bölüm ("room" | "suspects" | "accuse") ve nedeni.

    mode="full": elindeki bir delille yakalanabilecek bir yalan varsa sorguya gönder,
    böylece oyuncu yüzleştirmeyi ilk fırsatta öğrenir. Yoksa delil toplamaya devam,
    hepsi bittiyse suçlamaya.
    mode="phase": hangi delilin işe yaradığını ele vermeden yalnızca aşamayı söyler.
    """
    collected = {c["id"] for c in get_collected_clues(session_id)} if session_id else set()
    caught = get_caught_contradiction_ids(session_id) if session_id else set()

    with get_connection() as conn:
        rows = conn.execute(
            """SELECT ct.id, ct.clue_id, s.trigger_type, s.trigger_clue
               FROM contradictions ct
               JOIN statements s ON s.id = ct.statement_id
               JOIN suspects su ON su.id = s.suspect_id
               WHERE su.scenario_key = ?""",
            (scenario_key,),
        ).fetchall()

    def catchable(r) -> bool:
        statement_visible = r["trigger_type"] == "initial" or r["trigger_clue"] in collected
        return r["id"] not in caught and r["clue_id"] in collected and statement_visible

    total_clues, total_contradictions = _scenario_totals(scenario_key)
    if mode == "phase":
        if len(collected) < total_clues:
            return "room", "Olay yerinde hâlâ bulunmamış deliller var."
        if len(caught) < total_contradictions:
            return "suspects", "Deliller tamam. Şüphelilerin ifadelerini delillerle sına."
        return "accuse", "Soruşturma tamamlandı. Katilin kim olduğuna karar ver."

    if any(catchable(r) for r in rows):
        return "suspects", "Elindeki delillerle bir şüphelinin yalanını yakalayabilirsin."
    if len(collected) < total_clues:
        if not collected:
            return "room", "Olay yerindeki sarı büyüteçlere tıklayarak ilk delilini bul."
        return "room", f"Bulunacak {total_clues - len(collected)} delil daha var. Odaları gezmeye devam et."
    return "accuse", "Tüm delilleri topladın. Katilin kim olduğuna karar verme zamanı."


def _tab_highlight_css(tabs: list[str], next_tab: str, current_tab: str, reference_tab: str) -> str:
    """Sıradaki bölümü 'SIRADAKİ' rozeti ve nabızla işaretler; başvuru bölümünü söndürür."""
    sel = '.st-key-game_tab div[role="radiogroup"] > label:nth-child({})'
    css = ""
    if reference_tab in tabs:
        ref = sel.format(tabs.index(reference_tab) + 1)
        css += f"{ref}:not(:has(input:checked)) {{ border-style: dashed; opacity: 0.72; }}"
    if next_tab in tabs and next_tab != current_tab:
        nxt = sel.format(tabs.index(next_tab) + 1)
        css += f"""
            {nxt} {{ border: 2px solid #d4af37; animation: next-pulse 1.6s ease-in-out infinite; }}
            {nxt}::after {{
                content: "SIRADAKİ";
                position: absolute; top: -10px; right: 10px;
                background: #d4af37; color: #0b0e14;
                font-size: 10px; font-weight: 800; letter-spacing: 1.5px;
                padding: 1px 8px; border-radius: 999px;
            }}"""
    return f"<style>{css}</style>"


def _meter(icon: str, label: str, value: int, total: int, red: bool = False) -> str:
    pct = int(100 * value / total) if total else 0
    return (
        f'<span class="hud-meter">{icon} {label} <b>{value}/{total}</b>'
        f'<span class="hud-bar{" red" if red else ""}"><i style="width:{pct}%"></i></span></span>'
    )


def _render_ambient(scenario_key: str) -> None:
    """Olay Yeri'nde en son seçilen mekânın ambiyans sesi (gizli oynatıcı)."""
    st.session_state.setdefault("audio_enabled", True)
    if not st.session_state.audio_enabled:
        return
    rooms = [dict(r) for r in get_rooms_by_scenario(scenario_key)]
    if not rooms:
        return
    selected = st.session_state.get("room_id_selector")
    room = next((r for r in rooms if r["id"] == selected), rooms[0])
    path = asset_path(room.get("ambient_path") or "")
    if path:
        with st.container(key="ambient"):
            st.audio(path, format="audio/mp3", loop=True, autoplay=True)


def render_hud(session_id, scenario_key: str, tabs: list[str], current_tab: str,
               step_tabs: dict[str, str], reference_tab: str) -> None:
    """Oyun alanının üstündeki gösterge: vaka, ilerleme, görev ve oyun kontrolleri.

    step_tabs, next_step() sonucunu menü etiketlerine çevirir: {"room": "🔎 Olay Yeri", ...}.
    """
    apply_game_theme()
    scenario = get_scenario_by_slug(scenario_key)
    title = esc(scenario["title"]) if scenario else ""
    level = scenario["level"] if scenario else ""

    total_clues, total_contradictions = _scenario_totals(scenario_key)
    found_clues = len(get_collected_clues(session_id)) if session_id else 0
    caught = len(get_caught_contradictions(session_id)) if session_id else 0

    mode = guidance_mode(scenario_key)
    if mode == "none":
        next_tab, reason = current_tab, ""  # zor seviye: rozet ve yönlendirme yok
    else:
        step, reason = next_step(session_id, scenario_key, mode)
        next_tab = step_tabs[step]
    st.markdown(_tab_highlight_css(tabs, next_tab, current_tab, reference_tab), unsafe_allow_html=True)

    if mode == "none":
        objective = "<b>GÖREV</b> &nbsp;Zor seviye: yönlendirme yok, dedektif sensin."
    elif next_tab == current_tab:
        objective = f"<b>GÖREV</b> &nbsp;🎯 {reason}"
    else:
        objective = f"<b>GÖREV</b> &nbsp;➜ Sıradaki: <strong>{next_tab}</strong> · {reason}"

    with st.container(key="hud"):
        c_info, c_go, c_brief, c_sound, c_menu = st.columns(
            [5.5, 1.5, 1.15, 0.65, 0.65], vertical_alignment="center"
        )
        with c_info:
            raw_html(f"""
                <div class="hud-row">
                    <span class="hud-case">🕵️ {title}</span>
                    <span class="hud-lvl" style="color:{level_color(level)}">{esc(level)}</span>
                    {_meter("🔎", "Delil", found_clues, total_clues)}
                    {_meter("⚡", "Çelişki", caught, total_contradictions, red=True)}
                </div>
                <div class="hud-obj">{objective}</div>
            """)
        with c_go:
            if next_tab != current_tab and st.button(
                f"{next_tab.split(' ', 1)[0]} Oraya git ➜", type="primary", width="stretch", key="hud_go"
            ):
                st.session_state.goto_tab = next_tab
                st.rerun()
        with c_brief:
            if st.button("📖 Brifing", width="stretch", key="hud_brief"):
                st.session_state[_brief_key(session_id)] = False
                st.rerun()
        with c_sound:
            st.session_state.setdefault("audio_enabled", True)
            on = st.session_state.audio_enabled
            if st.button("🔊" if on else "🔇", width="stretch", key="hud_sound",
                         help="Ambiyans sesini kapat" if on else "Ambiyans sesini aç"):
                st.session_state.audio_enabled = not on
                st.rerun()
        with c_menu:
            if st.button("☰", width="stretch", key="hud_menu", help="Vaka arşivine dön"):
                go_home()
    _render_ambient(scenario_key)
