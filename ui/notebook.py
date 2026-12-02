import sys
import os
import html

# Ana dizini Python yoluna ekle (engine ve db klasörlerini bulabilmesi için)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
from engine import clue_engine, contradiction


def _to_dict(row) -> dict:
    """sqlite3.Row veya dict objesini güvenli biçimde dict'e çevirir."""
    if row is None:
        return {}
    if isinstance(row, dict):
        return row
    return dict(row)


class NotebookUI:
    def __init__(self, engine=None):
        self.engine = engine

    def apply_notebook_styles(self):
        """room_view.py ile uyumlu koyu noir dedektif not defteri stilleri."""
        st.markdown("""
            <style>
            @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Inter:wght@400;500;600&display=swap');

            .notebook-header {
                background: linear-gradient(90deg, rgba(20, 24, 33, 0.95) 0%, rgba(30, 36, 48, 0.88) 100%);
                border: 1px solid rgba(212, 175, 55, 0.45);
                border-left: 6px solid #d4af37;
                border-radius: 10px;
                padding: 16px 22px;
                margin-bottom: 18px;
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.6);
            }
            .notebook-header-title {
                font-family: 'Cinzel', serif;
                font-size: 24px;
                font-weight: 700;
                color: #f6e05e;
                letter-spacing: 1.4px;
                margin-bottom: 4px;
            }
            .notebook-header-sub {
                color: #a0aec0;
                font-size: 14px;
            }

            .notebook-banner {
                background: linear-gradient(90deg, rgba(20, 24, 33, 0.95) 0%, rgba(30, 36, 48, 0.85) 100%);
                border: 1px solid rgba(212, 175, 55, 0.4);
                border-left: 5px solid #d4af37;
                border-radius: 10px;
                padding: 14px 20px;
                margin-bottom: 14px;
                box-shadow: 0 6px 18px rgba(0, 0, 0, 0.5);
            }
            .notebook-banner-title {
                font-family: 'Cinzel', serif;
                font-size: 17px;
                font-weight: 700;
                color: #f6e05e;
                margin-bottom: 4px;
            }
            .notebook-banner-sub {
                font-size: 13px;
                color: #cbd5e0;
            }

            .nb-stat-card {
                background: rgba(18, 22, 30, 0.9);
                border: 1px solid rgba(212, 175, 55, 0.3);
                border-radius: 10px;
                padding: 12px 16px;
                text-align: center;
                margin-bottom: 14px;
            }
            .nb-stat-value {
                font-family: 'Cinzel', serif;
                font-size: 26px;
                font-weight: 700;
                color: #f6e05e;
                line-height: 1.2;
            }
            .nb-stat-label {
                font-size: 12px;
                color: #a0aec0;
                letter-spacing: 0.6px;
                text-transform: uppercase;
                margin-top: 4px;
            }

            .nb-clue-card {
                background: linear-gradient(145deg, rgba(23, 28, 38, 0.94) 0%, rgba(14, 17, 24, 0.96) 100%);
                border: 1px solid rgba(212, 175, 55, 0.25);
                border-radius: 12px;
                padding: 16px 18px;
                margin-bottom: 12px;
                box-shadow: 0 8px 22px rgba(0, 0, 0, 0.5);
                transition: all 0.25s ease;
            }
            .nb-clue-card:hover {
                border-color: rgba(212, 175, 55, 0.65);
                transform: translateY(-2px);
            }
            .nb-clue-card-key {
                border: 1px solid rgba(246, 224, 94, 0.55);
                box-shadow: 0 8px 24px rgba(212, 175, 55, 0.14);
            }
            .nb-badge-row {
                display: flex;
                flex-wrap: wrap;
                gap: 6px;
                margin-bottom: 10px;
            }
            .clue-type-badge {
                display: inline-block;
                padding: 3px 10px;
                border-radius: 6px;
                font-size: 12px;
                font-weight: 600;
                letter-spacing: 0.4px;
            }
            .key-clue-badge {
                display: inline-block;
                background: rgba(212, 175, 55, 0.22);
                color: #f6e05e;
                border: 1px solid #d4af37;
                padding: 3px 10px;
                border-radius: 6px;
                font-size: 12px;
                font-weight: 700;
            }
            .room-tag-badge {
                display: inline-block;
                background: rgba(79, 209, 197, 0.15);
                color: #81e6d9;
                border: 1px solid rgba(79, 209, 197, 0.45);
                padding: 3px 9px;
                border-radius: 6px;
                font-size: 11px;
                font-weight: 600;
            }
            .nb-clue-title {
                font-family: 'Cinzel', serif;
                font-size: 18px;
                font-weight: 700;
                color: #ffffff;
                margin-bottom: 6px;
            }
            .nb-clue-desc {
                font-size: 13px;
                color: #cbd5e0;
                line-height: 1.55;
            }

            .nb-contradiction-card {
                background: linear-gradient(145deg, rgba(36, 18, 22, 0.94) 0%, rgba(18, 12, 15, 0.96) 100%);
                border: 1px solid rgba(229, 62, 62, 0.45);
                border-left: 5px solid #e53e3e;
                border-radius: 12px;
                padding: 16px 20px;
                margin-bottom: 14px;
                box-shadow: 0 8px 22px rgba(0, 0, 0, 0.55);
            }
            .nb-contradiction-tag {
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 1.2px;
                color: #fc8181;
                text-transform: uppercase;
                margin-bottom: 8px;
            }
            .nb-statement-quote {
                background: rgba(255, 255, 255, 0.04);
                border-left: 3px solid #a0aec0;
                padding: 8px 12px;
                border-radius: 4px;
                font-style: italic;
                color: #e2e8f0;
                font-size: 14px;
                margin-bottom: 10px;
            }
            .nb-contradiction-meta {
                font-size: 13px;
                color: #f6e05e;
                margin-bottom: 8px;
            }
            .nb-contradiction-exp {
                font-size: 13.5px;
                color: #fed7d7;
                line-height: 1.55;
            }

            .nb-empty-box {
                background: rgba(18, 22, 30, 0.82);
                border: 1px dashed rgba(212, 175, 55, 0.35);
                border-radius: 10px;
                padding: 24px 20px;
                text-align: center;
                color: #a0aec0;
                font-size: 14px;
                margin-top: 8px;
            }
            </style>
        """, unsafe_allow_html=True)

    def _resolve_session_id(self, session_id=None):
        if session_id is not None:
            return session_id
        return st.session_state.get("session_id")

    def _fetch_collected_clues(self, session_id=None) -> list[dict]:
        sid = self._resolve_session_id(session_id)
        if sid is None:
            return []

        if self.engine is not None and hasattr(self.engine, "get_collected_clues"):
            raw_clues = self.engine.get_collected_clues(sid)
        else:
            raw_clues = clue_engine.get_collected_clues(sid)

        return [_to_dict(c) for c in (raw_clues or []) if c is not None]

    def _fetch_caught_contradictions(self, session_id=None) -> list[dict]:
        sid = self._resolve_session_id(session_id)
        if sid is None:
            return []

        if self.engine is not None and hasattr(self.engine, "get_caught_contradictions"):
            raw_items = self.engine.get_caught_contradictions(sid)
        else:
            raw_items = contradiction.get_caught_contradictions(sid)

        return [_to_dict(item) for item in (raw_items or []) if item is not None]

    def _get_room_map(self) -> dict:
        try:
            rooms = clue_engine.get_rooms()
            return {_to_dict(r).get("id"): _to_dict(r).get("name", "") for r in (rooms or [])}
        except Exception:
            return {}

    def _extract_clue_type(self, clue: dict) -> str:
        return str(
            clue.get("clue_type")
            or clue.get("type")
            or clue.get("category")
            or ""
        ).strip().lower()

    def get_clue_visuals(self, clue_type: str) -> dict:
        """İpucu türüne göre (physical / document / witness) ikon, etiket ve renk döner."""
        normalized_type = (clue_type or "").strip().lower()

        aliases = {
            "fiziksel": "physical",
            "belge": "document",
            "doküman": "document",
            "dokuman": "document",
            "tanık": "witness",
            "tanik": "witness",
            "ifade": "witness",
        }
        normalized_type = aliases.get(normalized_type, normalized_type)

        visuals_map = {
            "physical": {
                "key": "physical",
                "icon": "🔍",
                "label": "Fiziksel Kanıt",
                "color": "#fbd38d",
                "bg_color": "rgba(156, 66, 33, 0.30)",
                "border_color": "#dd6b20",
            },
            "document": {
                "key": "document",
                "icon": "📜",
                "label": "Belge / Doküman",
                "color": "#90cdf4",
                "bg_color": "rgba(43, 108, 176, 0.30)",
                "border_color": "#3182ce",
            },
            "witness": {
                "key": "witness",
                "icon": "🗣️",
                "label": "Tanık İfadesi",
                "color": "#d6bcfa",
                "bg_color": "rgba(107, 70, 193, 0.30)",
                "border_color": "#805ad5",
            },
        }

        return visuals_map.get(
            normalized_type,
            {
                "key": "other",
                "icon": "📌",
                "label": "Genel İpucu",
                "color": "#e2e8f0",
                "bg_color": "rgba(74, 85, 104, 0.35)",
                "border_color": "#718096",
            },
        )

    def show_key_clue_count(self, clues: list):
        """Toplanan ipuçları içindeki anahtar ipucu (is_key_clue) sayısını ve özetini gösterir."""
        self.apply_notebook_styles()

        clue_dicts = [_to_dict(c) for c in (clues or []) if c is not None]
        total_collected = len(clue_dicts)
        key_clues = [c for c in clue_dicts if bool(c.get("is_key_clue", False))]
        key_count = len(key_clues)

        st.markdown(f"""
            <div class="notebook-banner">
                <div class="notebook-banner-title">🔑 KRİTİK DELİL ÖZETİ</div>
                <div class="notebook-banner-sub">
                    Toplanan <strong>{total_collected}</strong> ipucundan
                    <strong style="color: #f6e05e;">{key_count}</strong> tanesi vakayı çözecek <strong>Anahtar İpucu</strong>.
                </div>
            </div>
        """, unsafe_allow_html=True)

        if total_collected == 0:
            st.info("Henüz toplanmış bir ipucu yok. Odaları inceleyerek kanıt toplamaya başlayabilirsiniz.")
        else:
            ratio = key_count / total_collected
            st.progress(ratio, text=f"Anahtar İpucu Oranı: {key_count} / {total_collected}")

    def _render_single_clue_card(self, clue: dict, room_map: dict):
        clue_type = self._extract_clue_type(clue)
        visuals = self.get_clue_visuals(clue_type)
        is_key = bool(clue.get("is_key_clue", False))

        name = html.escape(str(clue.get("name", "Bilinmeyen İpucu")))
        desc = html.escape(str(clue.get("description", "")))
        room_name = room_map.get(clue.get("room_id"), clue.get("room_name", ""))

        type_badge = (
            f'<span class="clue-type-badge" style="color: {visuals["color"]}; '
            f'background: {visuals["bg_color"]}; border: 1px solid {visuals["border_color"]};">'
            f'{visuals["icon"]} {visuals["label"]}</span>'
        )
        key_badge = '<span class="key-clue-badge">🔑 Anahtar İpucu</span>' if is_key else ""
        room_badge = (
            f'<span class="room-tag-badge">📍 {html.escape(str(room_name))}</span>'
            if room_name else ""
        )

        card_class = "nb-clue-card nb-clue-card-key" if is_key else "nb-clue-card"

        st.markdown(f"""
            <div class="{card_class}" style="border-left: 4px solid {visuals['border_color']};">
                <div class="nb-badge-row">
                    {type_badge}
                    {key_badge}
                    {room_badge}
                </div>
                <div class="nb-clue-title">{visuals['icon']} {name}</div>
                <div class="nb-clue-desc">{desc}</div>
            </div>
        """, unsafe_allow_html=True)

        details = str(clue.get("details", "") or "").strip()
        suspect_hint = str(clue.get("suspect_hint", "") or "").strip()
        if details or suspect_hint:
            with st.expander("🔬 Kriminal Notlar ve Detaylar"):
                if details:
                    st.write(details)
                if suspect_hint:
                    st.markdown(f"**💡 Dedektif Notu:** {suspect_hint}")

    def show_collected_clues(self, session_id=None, show_summary: bool = True):
        """Oyuncunun topladığı tüm ipuçlarını filtreleme ve arama seçenekleriyle listeler."""
        self.apply_notebook_styles()
        clues = self._fetch_collected_clues(session_id)

        if show_summary:
            self.show_key_clue_count(clues)

        if not clues:
            st.markdown("""
                <div class="nb-empty-box">
                    📓 Not defterinde henüz kayıtlı bir ipucu bulunmuyor.<br>
                    Olay yerlerini inceleyip delilleri çantaya ekledikçe burada görünecektir.
                </div>
            """, unsafe_allow_html=True)
            return

        # Filtreleme ve arama çubuğu
        f_col1, f_col2, f_col3 = st.columns([1.4, 1.4, 1.1])
        with f_col1:
            selected_filter = st.selectbox(
                "İpucu Türü",
                options=["all", "physical", "document", "witness"],
                format_func=lambda x: {
                    "all": "📂 Tümü",
                    "physical": "🔍 Fiziksel Kanıt",
                    "document": "📜 Belge / Doküman",
                    "witness": "🗣️ Tanık İfadesi",
                }[x],
                key="notebook_filter_type",
            )
        with f_col2:
            search_query = st.text_input(
                "İpucu Ara",
                placeholder="İsim veya açıklamada ara...",
                key="notebook_search_query",
            ).strip().lower()
        with f_col3:
            st.write("")
            st.write("")
            only_key = st.toggle("🔑 Sadece Anahtar", value=False, key="notebook_only_key_clues")

        filtered_clues = []
        for clue in clues:
            visuals = self.get_clue_visuals(self._extract_clue_type(clue))
            if selected_filter != "all" and visuals["key"] != selected_filter:
                continue
            if only_key and not bool(clue.get("is_key_clue", False)):
                continue
            if search_query:
                haystack = f"{clue.get('name', '')} {clue.get('description', '')} {clue.get('details', '')}".lower()
                if search_query not in haystack:
                    continue
            filtered_clues.append(clue)

        if not filtered_clues:
            st.markdown("""
                <div class="nb-empty-box">
                    🔎 Seçtiğiniz filtrelere uyan bir ipucu bulunamadı.
                </div>
            """, unsafe_allow_html=True)
            return

        room_map = self._get_room_map()
        for i in range(0, len(filtered_clues), 2):
            col_left, col_right = st.columns(2)
            with col_left:
                self._render_single_clue_card(filtered_clues[i], room_map)
            if i + 1 < len(filtered_clues):
                with col_right:
                    self._render_single_clue_card(filtered_clues[i + 1], room_map)

    def list_caught_contradictions(self, session_id=None):
        """Oturum boyunca yakalanan tüm çelişkileri noir vaka kartları halinde listeler."""
        self.apply_notebook_styles()
        contradictions = self._fetch_caught_contradictions(session_id)

        st.markdown(f"""
            <div class="notebook-banner" style="border-left-color: #e53e3e;">
                <div class="notebook-banner-title" style="color: #fc8181;">⚡ YAKALANAN ÇELİŞKİLER</div>
                <div class="notebook-banner-sub">
                    Sorgular sırasında kanıtlarla çürütülen toplam
                    <strong style="color: #fc8181;">{len(contradictions)}</strong> çelişki kaydedildi.
                </div>
            </div>
        """, unsafe_allow_html=True)

        if not contradictions:
            st.markdown("""
                <div class="nb-empty-box">
                    ⚖️ Henüz yakalanmış bir çelişki yok.<br>
                    Şüphelilerin ifadelerini topladığınız delillerle yüzleştirdiğinizde yakalanan yalanlar burada listelenir.
                </div>
            """, unsafe_allow_html=True)
            return

        for idx, item in enumerate(contradictions, start=1):
            statement_text = html.escape(str(item.get("statement_content", "İfade metni bulunamadı.")))
            clue_name = html.escape(str(item.get("clue_name", "Bilinmeyen Kanıt")))
            explanation = html.escape(str(item.get("explanation", "")))

            st.markdown(f"""
                <div class="nb-contradiction-card">
                    <div class="nb-contradiction-tag">⚡ ÇELİŞKİ KAYDI #{idx:02d}</div>
                    <div class="nb-statement-quote">🗣️ "{statement_text}"</div>
                    <div class="nb-contradiction-meta">📌 <strong>Çürütülen Kanıt:</strong> {clue_name}</div>
                    <div class="nb-contradiction-exp">⚖️ <strong>Analiz:</strong> {explanation}</div>
                </div>
            """, unsafe_allow_html=True)

    def render(self, session_id=None):
        """Dedektif Not Defteri ekranının tamamını sekmeli düzende çizer."""
        self.apply_notebook_styles()
        sid = self._resolve_session_id(session_id)

        clues = self._fetch_collected_clues(sid)
        contradictions = self._fetch_caught_contradictions(sid)
        key_count = sum(1 for c in clues if bool(c.get("is_key_clue", False)))

        st.markdown("""
            <div class="notebook-header">
                <div class="notebook-header-title">📓 DEDEKTİF NOT DEFTERİ</div>
                <div class="notebook-header-sub">
                    Toplanan tüm delilleri inceleyin, anahtar ipuçlarını takip edin ve yakaladığınız çelişkileri karşılaştırın.
                </div>
            </div>
        """, unsafe_allow_html=True)

        s1, s2, s3 = st.columns(3)
        with s1:
            st.markdown(f"""
                <div class="nb-stat-card">
                    <div class="nb-stat-value">{len(clues)}</div>
                    <div class="nb-stat-label">Toplam İpucu</div>
                </div>
            """, unsafe_allow_html=True)
        with s2:
            st.markdown(f"""
                <div class="nb-stat-card">
                    <div class="nb-stat-value">{key_count}</div>
                    <div class="nb-stat-label">🔑 Anahtar İpucu</div>
                </div>
            """, unsafe_allow_html=True)
        with s3:
            st.markdown(f"""
                <div class="nb-stat-card">
                    <div class="nb-stat-value" style="color: #fc8181;">{len(contradictions)}</div>
                    <div class="nb-stat-label">⚡ Yakalanan Çelişki</div>
                </div>
            """, unsafe_allow_html=True)

        tab_clues, tab_contradictions = st.tabs([
            f"🔍 Toplanan İpuçları ({len(clues)})",
            f"⚡ Yakalanan Çelişkiler ({len(contradictions)})",
        ])

        with tab_clues:
            self.show_collected_clues(session_id=sid, show_summary=True)

        with tab_contradictions:
            self.list_caught_contradictions(session_id=sid)


def render_notebook(session_id: int = None):
    """app.py entegrasyonu için ana not defteri görünümü (room_view ile uyumlu)."""
    notebook = NotebookUI()
    notebook.render(session_id=session_id)


# Olası alternatif isimlendirme için takma ad
render_notebook_view = render_notebook