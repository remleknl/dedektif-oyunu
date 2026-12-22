"""Sorgu Odası: şüpheli seçimi, ifadeler (konuşma balonları) ve delille yüzleştirme."""
from __future__ import annotations

import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st

from engine import clue_engine, contradiction, interrogation
from ui.theme import esc, initials, mugshot_svg, raw_html

# Yanlış delil sunulunca şüphelinin verdiği tepkiler (sırayla döner)
_SMUG_REPLIES = [
    "Bu neyi kanıtlıyor ki dedektif?",
    "Hıh. Daha iyisini bulmalısın.",
    "Bununla mı beni suçlayacaksın?",
    "Zamanımı boşa harcıyorsun.",
]

_CSS = """
<style>
/* ── Şüpheli seçimi ── */
div[class*="st-key-pick_"] {
    background: linear-gradient(180deg, #171c27 0%, #10141c 100%);
    border: 1px solid rgba(212,175,55,0.22); border-radius: 12px; padding: 10px;
    transition: border-color .15s ease, transform .15s ease;
}
div[class*="st-key-pick_"]:hover { border-color: rgba(212,175,55,0.6); transform: translateY(-2px); }
div[class*="st-key-pick_cur_"] { border-color: #f6e05e; box-shadow: 0 0 0 1px rgba(246,224,94,0.4); }
.pick { display: flex; gap: 12px; align-items: center; }
.pick .mini { width: 58px; flex: 0 0 58px; }
.pick .nm { font-family: 'Cinzel', serif; font-weight: 800; color: #f6e05e; font-size: 15px; }
.pick .lies { font-size: 12px; color: #a0aec0; }
.pick .lies b { color: #fc8181; }

/* ── Dosya ── */
.file-card .nm { font-family: 'Cinzel', serif; font-weight: 900; color: #f6e05e; font-size: 22px; margin-top: 10px; }
.file-card .row { font-size: 13.5px; color: #cbd5e0; line-height: 1.55; margin-top: 8px; }
.file-card .row b { color: #d4af37; font-family: 'Special Elite', monospace; font-weight: 400; letter-spacing: 1.5px;
                    display: block; font-size: 11.5px; }

/* ── Masadaki delil ── */
.table-clue { font-size: 13.5px; color: #e2e8f0; }
.table-clue b { color: #f6e05e; }

/* ── Konuşma ── */
.talk { display: flex; gap: 12px; align-items: flex-start; margin-top: 14px; }
.talk .av { flex: 0 0 42px; height: 42px; border-radius: 50%; background: #262c3a; color: #f6e05e;
            display: flex; align-items: center; justify-content: center; font-family: 'Cinzel', serif;
            font-weight: 800; border: 1px solid rgba(212,175,55,0.45); }
.bubble { position: relative; flex: 1; background: #1a1f2b; border: 1px solid rgba(212,175,55,0.22);
          border-radius: 4px 14px 14px 14px; padding: 12px 16px; }
.bubble .q { font-family: 'Special Elite', monospace; font-size: 16.5px; line-height: 1.6; color: #e2e8f0; }
.bubble .meta { font-size: 11px; letter-spacing: 2px; color: #a0aec0; margin-bottom: 4px; }
.bubble .new { color: #90cdf4; }
.bubble.lie { border-color: rgba(229,62,62,0.7); background: linear-gradient(180deg, #2a1717 0%, #1d1212 100%); }
.bubble.lie .q { text-decoration: line-through rgba(252,129,129,0.55); color: #cbd5e0; }
.bubble .stamp { position: absolute; right: 16px; top: 50%; margin-top: -18px; color: #f56565; font-size: 22px;
                 background: rgba(20,10,10,0.6); }
.reply { margin: 8px 0 0 54px; padding: 10px 14px; border-radius: 14px 4px 14px 14px; font-size: 14px; line-height: 1.55; }
.reply.win { background: rgba(212,175,55,0.12); border: 1px solid rgba(212,175,55,0.45); color: #f6e05e; }
.reply.fail { background: rgba(160,174,192,0.08); border: 1px dashed rgba(160,174,192,0.4); color: #cbd5e0; }
div[class*="st-key-confront_"] { margin: 6px 0 0 54px; }
</style>
"""


def apply_suspect_theme() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def _pick_suspect(suspects: list[dict], caught_by_suspect: dict[int, int]) -> dict:
    """Üstteki şüpheli kartları; seçili şüpheliyi döndürür."""
    ids = [s["id"] for s in suspects]
    if st.session_state.get("interrogated_suspect") not in ids:
        st.session_state.interrogated_suspect = ids[0]

    cols = st.columns(len(suspects))
    for col, s in zip(cols, suspects):
        is_cur = s["id"] == st.session_state.interrogated_suspect
        lies = caught_by_suspect.get(s["id"], 0)
        with col, st.container(key=f"pick_{'cur_' if is_cur else ''}{s['id']}"):
            raw_html(f"""
                    <div class="pick">
                        <div class="mini">{mugshot_svg(s['name'], s['id'])}</div>
                        <div>
                            <div class="nm">{esc(s['name'])}</div>
                            <div class="lies">⚡ Yakalanan yalan: <b>{lies}</b></div>
                        </div>
                    </div>
                """)
            if is_cur:
                st.button("🎙️ Sorguda", key=f"suspect_pick_{s['id']}", width="stretch", disabled=True)
            elif st.button("Sorgula ➜", key=f"suspect_pick_{s['id']}", width="stretch"):
                st.session_state.interrogated_suspect = s["id"]
                st.session_state.pop("last_fail", None)
                st.rerun()
    return next(s for s in suspects if s["id"] == st.session_state.interrogated_suspect)


def _confront_row(session_id: int, suspect: dict, stmt_id: int, collected_clues: list[dict], active_clue) -> None:
    with st.container(key=f"confront_{stmt_id}"):
        if not collected_clues:
            st.caption("🔎 Yüzleştirmek için önce Olay Yeri'nden delil toplamalısın.")
            return
        clue_options = {c["id"]: c["name"] for c in collected_clues}
        clue_ids = list(clue_options.keys())
        # Yalnızca "Çantaya Koy ve Sorgula" ile masaya konan delil hazır seçili gelir.
        default_index = clue_ids.index(active_clue["id"]) if active_clue and active_clue.get("id") in clue_ids else None

        c_sel, c_btn = st.columns([3, 1.2], vertical_alignment="bottom")
        with c_sel:
            chosen_clue_id = st.selectbox(
                "Sunulacak delil",
                options=clue_ids,
                index=default_index,
                placeholder="Çantandan bir delil seç…",
                format_func=lambda cid: f"📜 {clue_options[cid]}",
                key=f"clue_select_{stmt_id}",
                label_visibility="collapsed",
            )
        with c_btn:
            if st.button("⚡ Delili Sun", key=f"confront_btn_{stmt_id}", width="stretch",
                         type="primary", disabled=chosen_clue_id is None):
                interrogation.interrogate(session_id, suspect["id"], stmt_id)
                before = {s["id"] for s in interrogation.get_available_statements(session_id, suspect["id"])}
                result = contradiction.confront(session_id, stmt_id, chosen_clue_id)
                if result is not None:
                    st.session_state.just_caught = stmt_id
                    st.session_state.pop("last_fail", None)
                    st.toast("Yalanı yakaladın!", icon="⚡")
                    after = {s["id"] for s in interrogation.get_available_statements(session_id, suspect["id"])}
                    if after - before:
                        st.toast(f"{suspect['name']} köşeye sıkıştı ve yeni bir ifade verdi!", icon="🗣️")
                else:
                    fails = st.session_state.get("fail_count", 0)
                    st.session_state.fail_count = fails + 1
                    st.session_state.last_fail = {
                        "stmt": stmt_id,
                        "clue": clue_options[chosen_clue_id],
                        "reply": _SMUG_REPLIES[fails % len(_SMUG_REPLIES)],
                    }
                st.rerun()


def render_suspect_view(session_id: int, scenario_key: str | None = None):
    """Şüpheli seçimi, ifadeler ve çelişki yakalama ekranı."""
    apply_suspect_theme()

    suspects = [dict(s) for s in interrogation.get_suspects(scenario_key)]
    if not suspects:
        st.warning("Veritabanında kayıtlı şüpheli bulunamadı.")
        return

    collected_clues = [dict(c) for c in clue_engine.get_collected_clues(session_id)]
    caught_list = [dict(c) for c in contradiction.get_caught_contradictions(session_id)]
    caught_by_statement = {c["statement_id"]: c for c in caught_list}

    # Yakalanan yalanları şüpheliye göre say (ifade → şüpheli eşlemesi ifadelerden gelir)
    stmt_owner = {}
    for s in suspects:
        for row in interrogation.get_available_statements(session_id, s["id"]):
            stmt_owner[dict(row)["id"]] = s["id"]
    caught_by_suspect: dict[int, int] = {}
    for stmt_id in caught_by_statement:
        owner = stmt_owner.get(stmt_id)
        if owner is not None:
            caught_by_suspect[owner] = caught_by_suspect.get(owner, 0) + 1

    suspect = _pick_suspect(suspects, caught_by_suspect)

    active_clue = st.session_state.get("active_suspect_clue")
    just_caught = st.session_state.pop("just_caught", None)
    last_fail = st.session_state.get("last_fail")

    col_file, col_talk = st.columns([1, 2.4], gap="large")

    with col_file:
        raw_html(f"""
            <div class="g-panel file-card fade-up">
                {mugshot_svg(suspect['name'], suspect['id'])}
                <div class="nm">{esc(suspect['name'])}</div>
                <div class="row"><b>KİMLİK</b>{esc(suspect.get('description') or '—')}</div>
                <div class="row"><b>OLAY ANI (ALİBİ)</b>{esc(suspect.get('alibi') or 'Belirtilmemiş')}</div>
                <div class="row"><b>OLASI MOTİF</b>{esc(suspect.get('motive') or 'Bilinmiyor')}</div>
            </div>
        """)

    with col_talk:
        st.markdown(
            '<div class="g-eyebrow">SORGU ODASI · YALAN SÖYLEYEN BİR İFADEYE DOĞRU DELİLİ SUN</div>',
            unsafe_allow_html=True,
        )
        if active_clue:
            c_info, c_clear = st.columns([4, 1.2], vertical_alignment="center")
            with c_info:
                st.markdown(
                    f'<div class="g-panel table-clue">🎯 Masadaki delil: <b>{esc(active_clue["name"])}</b> '
                    f'— ifadelerin altında hazır seçili.</div>',
                    unsafe_allow_html=True,
                )
            with c_clear:
                if st.button("Masadan Kaldır", width="stretch"):
                    st.session_state.active_suspect_clue = None
                    st.rerun()

        statements = [dict(r) for r in interrogation.get_available_statements(session_id, suspect["id"])]
        if not statements:
            st.info("Bu şüphelinin şu an söyleyecek bir şeyi yok. Olay Yeri'nden daha fazla delil topla.")
            return

        av = esc(initials(suspect["name"]))
        for idx, stmt in enumerate(statements, start=1):
            stmt_id = stmt["id"]
            caught = caught_by_statement.get(stmt_id)
            failed_here = last_fail and last_fail.get("stmt") == stmt_id
            new_badge = ' · <span class="new">🔓 YALAN ÇÜRÜTÜLÜNCE AÇILAN İFADE</span>' \
                if stmt.get("trigger_type") == "after_clue" else ""
            stamp = f'<span class="stamp{" stamp-slam" if just_caught == stmt_id else ""}">YALAN!</span>' \
                if caught else ""
            classes = "bubble" + (" lie" if caught else "") + (" shake" if failed_here else "")

            raw_html(f"""
                <div class="talk fade-up">
                    <div class="av">{av}</div>
                    <div class="{classes}">
                        <div class="meta">İFADE #{idx:02d}{new_badge}</div>
                        <div class="q">"{esc(stmt['content'])}"</div>
                        {stamp}
                    </div>
                </div>
            """)

            if caught:
                st.markdown(
                    f'<div class="reply win">🕵️ <b>{esc(caught["clue_name"])}</b> ile çürüttün: '
                    f'{esc(caught["explanation"])}</div>',
                    unsafe_allow_html=True,
                )
                continue

            if failed_here:
                st.markdown(
                    f'<div class="reply fail">😏 <i>"{esc(last_fail["reply"])}"</i><br>'
                    f'<b>{esc(last_fail["clue"])}</b> bu ifadeyle çelişmiyor.</div>',
                    unsafe_allow_html=True,
                )
            _confront_row(session_id, suspect, stmt_id, collected_clues, active_clue)
