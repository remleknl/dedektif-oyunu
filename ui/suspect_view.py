from __future__ import annotations

import sys
import os

# Ana dizini Python yoluna ekle (engine klasörünü bulabilmesi için)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
from engine import interrogation, contradiction, clue_engine


def apply_suspect_theme():
    """K5 (room_view) ile uyumlu noir & altın dedektif teması."""
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Inter:wght@400;500;600&display=swap');

        .suspect-header {
            background: linear-gradient(90deg, rgba(20, 24, 33, 0.95) 0%, rgba(30, 36, 48, 0.85) 100%);
            border: 1px solid rgba(212, 175, 55, 0.4);
            border-left: 6px solid #d4af37;
            border-radius: 10px;
            padding: 16px 22px;
            margin-bottom: 20px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.6);
        }
        .suspect-header-title {
            font-family: 'Cinzel', serif;
            font-size: 26px;
            font-weight: 700;
            color: #f6e05e;
            letter-spacing: 1.5px;
            margin-bottom: 4px;
        }
        .suspect-header-sub {
            color: #a0aec0;
            font-size: 14px;
        }

        .suspect-profile-card {
            background: linear-gradient(145deg, rgba(23, 28, 38, 0.94) 0%, rgba(14, 17, 24, 0.96) 100%);
            border: 1px solid rgba(212, 175, 55, 0.35);
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 18px;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.5);
        }
        .suspect-name {
            font-family: 'Cinzel', serif;
            font-size: 22px;
            font-weight: 700;
            color: #f6e05e;
            margin-bottom: 8px;
        }
        .suspect-meta {
            font-size: 14px;
            color: #cbd5e0;
            line-height: 1.6;
            margin-bottom: 6px;
        }

        .statement-card {
            background: rgba(18, 22, 30, 0.9);
            border: 1px solid rgba(74, 85, 104, 0.6);
            border-left: 4px solid #d4af37;
            border-radius: 8px;
            padding: 14px 18px;
            margin-bottom: 10px;
            color: #e2e8f0;
        }
        .statement-card-caught {
            border-left: 4px solid #e53e3e;
            background: rgba(45, 20, 24, 0.85);
        }
        .statement-tag {
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1px;
            text-transform: uppercase;
            color: #d4af37;
            margin-bottom: 6px;
        }
        .statement-text {
            font-size: 15px;
            font-style: italic;
            line-height: 1.5;
            color: #f7fafc;
        }

        .badge-caught {
            display: inline-block;
            background: rgba(155, 44, 44, 0.35);
            color: #feb2b2;
            border: 1px solid #e53e3e;
            padding: 3px 10px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 600;
            margin-top: 8px;
        }
        .badge-clue-unlocked {
            display: inline-block;
            background: rgba(49, 130, 206, 0.25);
            color: #90cdf4;
            border: 1px solid #4299e1;
            padding: 2px 8px;
            border-radius: 6px;
            font-size: 11px;
            font-weight: 600;
            margin-left: 8px;
        }
        .contradiction-box {
            background: rgba(39, 103, 73, 0.25);
            border: 1px solid #38a169;
            border-left: 5px solid #48bb78;
            border-radius: 8px;
            padding: 14px 18px;
            margin-top: 10px;
            color: #e2e8f0;
        }
        </style>
    """, unsafe_allow_html=True)


def render_suspect_view(session_id: int, scenario_key: str | None = None):
    """Şüpheli listesi, sorgulama ve çelişki yakalama ekranı (K6)."""
    apply_suspect_theme()

    # Üst Başlık
    st.markdown("""
        <div class="suspect-header">
            <div class="suspect-header-title">🕵️ SORGU ODASI: ŞÜPHELİ İFADELERİ & YÜZLEŞTİRME</div>
            <div class="suspect-header-sub">Şüphelilerin ifadelerini inceleyin, topladığınız kanıtlarla yüzleştirerek yalanlarını ortaya çıkarın.</div>
        </div>
    """, unsafe_allow_html=True)

    # K5'in (room_view) gönderdiği aktif kanıt varsa bilgi göster
    active_clue = st.session_state.get("active_suspect_clue")
    if active_clue:
        c_info, c_clear = st.columns([4, 1])
        with c_info:
            st.info(f"🎯 **Sorgu Masasındaki Kanıt:** {active_clue['name']} — Aşağıdaki ifadelerle yüzleştirmek için hazır seçili.")
        with c_clear:
            if st.button("Masadan Kaldır", use_container_width=True):
                st.session_state.active_suspect_clue = None
                st.rerun()

    # 1. Şüphelileri getir (sqlite3.Row -> dict dönüşümü güvenli erişim sağlar)
    raw_suspects = interrogation.get_suspects(scenario_key)
    suspects = [dict(s) for s in raw_suspects]

    if not suspects:
        st.warning("Veritabanında kayıtlı şüpheli bulunamadı.")
        return

    # Toplanan ipuçları ve yakalanan çelişkiler
    collected_clues = [dict(c) for c in clue_engine.get_collected_clues(session_id)]
    caught_list = [dict(c) for c in contradiction.get_caught_contradictions(session_id)]
    caught_by_statement = {c["statement_id"]: c for c in caught_list}

    # 2. Şüpheli Seçimi
    col_list, col_detail = st.columns([1.1, 2.3], gap="large")

    with col_list:
        st.markdown("#### 👥 Şüpheliler")
        suspect_names = [s["name"] for s in suspects]
        selected_name = st.radio(
            "Sorgulanacak şüpheliyi seçin:",
            suspect_names,
            label_visibility="collapsed",
        )
        selected_suspect = next(s for s in suspects if s["name"] == selected_name)

        # Oturumda yakalanan çelişki özeti
        st.markdown("---")
        st.markdown(f"**⚡ Yakalanan Çelişkiler:** `{len(caught_list)}`")
        if caught_list:
            for item in caught_list:
                st.success(f"**{item['clue_name']}** → Çelişki yakalandı!")
        else:
            st.caption("Henüz yakalanmış bir çelişki yok.")

    # 3. Seçili Şüpheli Profili ve İfadeleri
    with col_detail:
        alibi_text = selected_suspect.get("alibi") or "Belirtilmemiş"
        motive_text = selected_suspect.get("motive") or "Bilinmiyor"

        st.markdown(f"""
            <div class="suspect-profile-card">
                <div class="suspect-name">👤 {selected_suspect['name']}</div>
                <div class="suspect-meta"><strong>Tanım:</strong> {selected_suspect['description']}</div>
                <div class="suspect-meta"><strong>🕒 Alibi (Olay Anı):</strong> {alibi_text}</div>
                <div class="suspect-meta"><strong>🎯 Olası Motif:</strong> {motive_text}</div>
            </div>
        """, unsafe_allow_html=True)

        st.markdown("#### 🗣️ İfadeler ve Sorgulama")

        raw_statements = interrogation.get_available_statements(session_id, selected_suspect["id"])
        statements = [dict(st_row) for st_row in raw_statements]

        if not statements:
            st.info("Bu şüphelinin şu an görülebilecek bir ifadesi yok. Odalardan daha fazla ipucu toplamayı deneyin.")
            return

        for idx, stmt in enumerate(statements, start=1):
            stmt_id = stmt["id"]
            is_caught = stmt_id in caught_by_statement
            card_class = "statement-card statement-card-caught" if is_caught else "statement-card"

            trigger_badge = ""
            if stmt.get("trigger_type") == "after_clue":
                trigger_badge = '<span class="badge-clue-unlocked">🔍 Kanıtla Açılan İfade</span>'

            caught_badge = '<div class="badge-caught">⚡ ÇELİŞKİ YAKALANDI</div>' if is_caught else ""

            st.markdown(f"""
                <div class="{card_class}">
                    <div class="statement-tag">İFADE #{idx:02d} {trigger_badge}</div>
                    <div class="statement-text">"{stmt['content']}"</div>
                    {caught_badge}
                </div>
            """, unsafe_allow_html=True)

            # Eğer bu ifadede çelişki zaten yakalandıysa açıklamasını göster
            if is_caught:
                caught_info = caught_by_statement[stmt_id]
                st.markdown(f"""
                    <div class="contradiction-box">
                        <strong>⚖️ Çürütülen İfade ({caught_info['clue_name']}):</strong><br>
                        {caught_info['explanation']}
                    </div>
                """, unsafe_allow_html=True)
                st.write("")
                continue

            # Sorgulama kaydı ve Yüzleştirme alanı
            with st.expander(f"⚖️ İfade #{idx:02d} üzerine sorgula / kanıtla yüzleştir"):
                if st.button("📝 Bu İfadeyi Sorgu Kaydına Ekle", key=f"interrogate_{stmt_id}"):
                    interrogation.interrogate(session_id, selected_suspect["id"], stmt_id)
                    st.toast("Sorgulama kaydedildi!", icon="📝")

                st.markdown("**Kanıtla Yüzleştir:**")
                if not collected_clues:
                    st.warning("Yüzleştirme yapabilmek için önce odalardan kanıt toplamalısınız.")
                else:
                    clue_options = {c["id"]: c["name"] for c in collected_clues}
                    clue_ids = list(clue_options.keys())

                    # K5'ten gelen active_suspect_clue varsa otomatik seçili gelsin
                    default_index = 0
                    if active_clue and active_clue.get("id") in clue_ids:
                        default_index = clue_ids.index(active_clue["id"])

                    chosen_clue_id = st.selectbox(
                        "Hangi kanıtı göstereceksiniz?",
                        options=clue_ids,
                        index=default_index,
                        format_func=lambda cid: f"📜 {clue_options[cid]}",
                        key=f"clue_select_{stmt_id}",
                    )

                    if st.button("⚡ Yüzleştir!", key=f"confront_btn_{stmt_id}", use_container_width=True):
                        interrogation.interrogate(session_id, selected_suspect["id"], stmt_id)
                        result = contradiction.confront(session_id, stmt_id, chosen_clue_id)

                        if result is not None:
                            st.success(f"🎯 **ÇELİŞKİ YAKALANDI!**\n\n{result['explanation']}")
                            st.toast("Büyük bir çelişki yakaladın!", icon="⚡")
                            st.rerun()
                        else:
                            st.error("❌ Şüpheli bu kanıt karşısında soğukkanlılığını korudu. Bu kanıt bu ifadeyle doğrudan çelişmiyor.")