"""Oyun içi rehber: tam ekran vaka brifingi, üst gösterge (HUD) ve bölüm menüsü stili.

Her senaryoda çalışır; metinler veritabanındaki senaryo ve şüpheli kayıtlarından gelir.
"""
from __future__ import annotations

import html

import streamlit as st

from db.db import get_caught_contradiction_ids, get_connection, get_scenario_by_slug
from engine.clue_engine import get_collected_clues
from engine.contradiction import get_caught_contradictions
from engine.interrogation import get_suspects

STEPS = [
    ("🔎", "Olay Yerini İncele",
     "Odaları gez, resimdeki sarı büyüteçlere tıkla ve delilleri çantana koy."),
    ("🗣️", "Şüphelileri Sorgula",
     "İfadeleri oku. Bazı ifadeler ancak ilgili delili bulunca ortaya çıkar."),
    ("⚡", "Yalanı Yakala",
     "Şüpheli bir ifadeyi doğru delille yüzleştir; çelişiyorsa yalan yakalanır."),
    ("⚖️", "Katili Suçla",
     "Emin olduğunda suçla. Tek hakkın var: yanlış kişi, kaybedilen vaka."),
]

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Courier+Prime:wght@400;700&display=swap');

.brief-hero {
    background: linear-gradient(135deg, rgba(20,24,33,0.97) 0%, rgba(38,30,22,0.94) 100%);
    border: 1px solid rgba(212,175,55,0.45);
    border-bottom: 3px solid #d4af37;
    border-radius: 14px;
    padding: 28px 32px;
    margin-bottom: 22px;
    box-shadow: 0 14px 36px rgba(0,0,0,0.7);
}
.brief-stamp {
    display: inline-block;
    font-family: 'Courier Prime', monospace;
    font-weight: 700;
    letter-spacing: 3px;
    color: #f56565;
    border: 2px solid #f56565;
    border-radius: 4px;
    padding: 2px 10px;
    font-size: 13px;
    transform: rotate(-2deg);
}
.brief-title {
    font-family: 'Cinzel', serif;
    font-size: 34px;
    font-weight: 800;
    color: #f6e05e;
    letter-spacing: 1.5px;
    margin: 14px 0 10px 0;
}
.brief-summary {
    font-family: 'Courier Prime', monospace;
    font-size: 17px;
    color: #e2e8f0;
    line-height: 1.6;
}
.brief-section {
    font-family: 'Cinzel', serif;
    font-size: 19px;
    font-weight: 700;
    color: #d4af37;
    letter-spacing: 1px;
    margin: 18px 0 10px 0;
}
.brief-card {
    background: rgba(26,31,43,0.92);
    border: 1px solid rgba(212,175,55,0.25);
    border-radius: 12px;
    padding: 16px 18px;
    height: 100%;
    min-height: 120px;
}
.brief-card-icon { font-size: 30px; }
.brief-card-step {
    font-size: 11px;
    letter-spacing: 2px;
    color: #a0aec0;
    margin-top: 6px;
}
.brief-card-title {
    font-weight: 700;
    color: #f6e05e;
    font-size: 16px;
    margin: 2px 0 6px 0;
}
.brief-card-text { color: #cbd5e0; font-size: 14px; line-height: 1.5; }

.hud {
    display: flex;
    align-items: center;
    gap: 18px;
    flex-wrap: wrap;
    background: rgba(18,22,30,0.92);
    border: 1px solid rgba(212,175,55,0.35);
    border-radius: 10px;
    padding: 10px 16px;
}
.hud-case { font-family: 'Cinzel', serif; font-weight: 700; color: #f6e05e; }
.hud-chip {
    background: rgba(212,175,55,0.12);
    border: 1px solid rgba(212,175,55,0.4);
    border-radius: 999px;
    padding: 3px 12px;
    font-size: 14px;
    color: #e2e8f0;
    white-space: nowrap;
}
.hud-hint { color: #a0aec0; font-size: 13px; }

/* Bölüm menüsü: radyo düğmelerini oyun butonlarına çevir (yalnızca game_tab) */
.st-key-game_tab div[role="radiogroup"] { gap: 10px; flex-wrap: wrap; }
.st-key-game_tab div[role="radiogroup"] > label {
    background: rgba(26,31,43,0.95);
    border: 1px solid rgba(212,175,55,0.3);
    border-radius: 10px;
    padding: 10px 22px;
    margin: 0;
    transition: all 0.15s ease;
}
.st-key-game_tab div[role="radiogroup"] > label > div:first-child { display: none; }
.st-key-game_tab div[role="radiogroup"] > label p { font-size: 16px; font-weight: 600; }
.st-key-game_tab div[role="radiogroup"] > label:hover {
    border-color: #d4af37;
    transform: translateY(-1px);
}
.st-key-game_tab div[role="radiogroup"] > label:has(input:checked) {
    background: linear-gradient(135deg, #d4af37 0%, #b7922a 100%);
    border-color: #f6e05e;
    box-shadow: 0 4px 14px rgba(212,175,55,0.35);
}
.st-key-game_tab div[role="radiogroup"] > label:has(input:checked) p { color: #0b0e14; }
.st-key-game_tab div[role="radiogroup"] > label { position: relative; }

@keyframes next-pulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(212,175,55,0.55); }
    50%      { box-shadow: 0 0 0 7px rgba(212,175,55,0); }
}
.hud-next { color: #f6e05e; font-weight: 600; font-size: 14px; }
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


def render_brief_screen(session_id, scenario_key: str) -> None:
    """Oyun alanından önce gelen tam ekran vaka dosyası."""
    apply_game_theme()
    scenario = get_scenario_by_slug(scenario_key)
    title = html.escape(scenario["title"], quote=False) if scenario else "Vaka"
    level = html.escape(scenario["level"], quote=False) if scenario else ""
    summary = html.escape(scenario["summary"], quote=False) if scenario else ""

    st.markdown(f"""
        <div class="brief-hero">
            <span class="brief-stamp">GİZLİ · VAKA DOSYASI · {level}</span>
            <div class="brief-title">🕵️ {title}</div>
            <div class="brief-summary">{summary}</div>
        </div>
    """, unsafe_allow_html=True)

    suspects = [dict(s) for s in get_suspects(scenario_key)]
    if suspects:
        st.markdown(
            f'<div class="brief-section">👥 Şüpheliler · Görevin: {len(suspects)} kişiden katili bul</div>',
            unsafe_allow_html=True,
        )
        for col, s in zip(st.columns(len(suspects)), suspects):
            with col:
                st.markdown(f"""
                    <div class="brief-card">
                        <div class="brief-card-icon">👤</div>
                        <div class="brief-card-title">{html.escape(s['name'], quote=False)}</div>
                        <div class="brief-card-text">{html.escape(s['description'] or '', quote=False)}</div>
                    </div>
                """, unsafe_allow_html=True)

    st.markdown('<div class="brief-section">📜 Nasıl Oynanır</div>', unsafe_allow_html=True)
    for i, (col, (icon, head, text)) in enumerate(zip(st.columns(len(STEPS)), STEPS), start=1):
        with col:
            st.markdown(f"""
                <div class="brief-card">
                    <div class="brief-card-icon">{icon}</div>
                    <div class="brief-card-step">ADIM {i}</div>
                    <div class="brief-card-title">{head}</div>
                    <div class="brief-card-text">{text}</div>
                </div>
            """, unsafe_allow_html=True)

    st.write("")
    c_back, _, c_start = st.columns([1, 2, 1.4])
    with c_back:
        if st.button("⬅️ Ana Menü", width="stretch", key="brief_back"):
            st.session_state.page = "home"
            st.session_state.session_id = None
            st.query_params.clear()
            st.rerun()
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
        css += f"{ref}:not(:has(input:checked)) {{ border-style: dashed; opacity: 0.7; }}"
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


def render_hud(session_id, scenario_key: str, tabs: list[str], current_tab: str,
               step_tabs: dict[str, str], reference_tab: str) -> None:
    """Oyun alanının üstündeki gösterge: vaka, ilerleme ve sıradaki adım.

    step_tabs, next_step() sonucunu menü etiketlerine çevirir: {"room": "🔎 Olay Yeri", ...}.
    """
    apply_game_theme()
    scenario = get_scenario_by_slug(scenario_key)
    title = html.escape(scenario["title"], quote=False) if scenario else ""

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
        guide = '<span class="hud-hint">Zor seviye: yönlendirme yok, dedektif sensin.</span>'
    elif next_tab == current_tab:
        guide = f'<span class="hud-next">🎯 {reason}</span>'
    else:
        guide = f'<span class="hud-next">➜ Sıradaki: {next_tab}</span><span class="hud-hint">{reason}</span>'

    c_hud, c_go, c_btn = st.columns([5, 1.3, 0.9], vertical_alignment="center")
    with c_hud:
        st.markdown(f"""
            <div class="hud">
                <span class="hud-case">🕵️ {title}</span>
                <span class="hud-chip">🔎 Delil {found_clues}/{total_clues}</span>
                <span class="hud-chip">⚡ Çelişki {caught}/{total_contradictions}</span>
                {guide}
            </div>
        """, unsafe_allow_html=True)
    with c_go:
        if next_tab != current_tab and st.button(
            f"{next_tab.split(' ', 1)[0]} Oraya git ➜", type="primary", width="stretch", key="hud_go"
        ):
            st.session_state.goto_tab = next_tab
            st.rerun()
    with c_btn:
        if st.button("📖 Brifing", width="stretch", key="hud_brief"):
            st.session_state[_brief_key(session_id)] = False
            st.rerun()
