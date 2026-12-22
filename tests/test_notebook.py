import sqlite3
from unittest.mock import MagicMock

import ui.notebook as notebook_mod
import ui.theme as theme_mod
from ui.notebook import NotebookUI, _to_dict, render_notebook, render_notebook_view


def _setup_mock_streamlit(monkeypatch, session_id=1):
    """Streamlit arayüz çağrılarını test ortamında güvenli şekilde taklit eder."""
    fake_st = MagicMock()
    fake_st.session_state = {"session_id": session_id}
    fake_st.columns.side_effect = lambda spec: [
        MagicMock() for _ in range(spec if isinstance(spec, int) else len(spec))
    ]
    fake_st.tabs.side_effect = lambda labels: [MagicMock() for _ in labels]
    fake_st.selectbox.return_value = "all"
    fake_st.text_input.return_value = ""
    fake_st.toggle.return_value = False
    monkeypatch.setattr(notebook_mod, "st", fake_st)
    monkeypatch.setattr(theme_mod, "st", fake_st)  # raw_html (delil kartları) da yakalansın
    return fake_st


def test_to_dict_handles_none_dict_and_sqlite_row():
    assert _to_dict(None) == {}
    assert _to_dict({"id": 1, "name": "Mektup"}) == {"id": 1, "name": "Mektup"}

    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT 5 AS id, 'Kırık Fincan' AS name").fetchone()
    conn.close()

    assert _to_dict(row) == {"id": 5, "name": "Kırık Fincan"}


def test_extract_clue_type_supports_multiple_keys():
    ui = NotebookUI()
    assert ui._extract_clue_type({"clue_type": " Physical "}) == "physical"
    assert ui._extract_clue_type({"type": "DOCUMENT"}) == "document"
    assert ui._extract_clue_type({"category": "Witness"}) == "witness"
    assert ui._extract_clue_type({}) == ""


def test_get_clue_visuals_known_aliases_and_fallback():
    ui = NotebookUI()

    assert ui.get_clue_visuals("physical")["key"] == "physical"
    assert ui.get_clue_visuals("fiziksel")["label"] == "Fiziksel Kanıt"

    assert ui.get_clue_visuals("belge")["key"] == "document"
    assert ui.get_clue_visuals("doküman")["label"] == "Belge / Doküman"

    assert ui.get_clue_visuals("tanık")["key"] == "witness"
    assert ui.get_clue_visuals("ifade")["label"] == "Tanık İfadesi"

    fallback = ui.get_clue_visuals("bilinmeyen_tur")
    assert fallback["key"] == "other"
    assert fallback["label"] == "Genel İpucu"


def test_resolve_session_id_priority(monkeypatch):
    _setup_mock_streamlit(monkeypatch, session_id=42)
    ui = NotebookUI()

    assert ui._resolve_session_id(7) == 7
    assert ui._resolve_session_id(None) == 42


def test_fetch_methods_with_custom_engine_and_missing_session():
    fake_engine = MagicMock()
    fake_engine.get_collected_clues.return_value = [
        {"id": 1, "name": "Kasa Anahtarı", "clue_type": "physical", "is_key_clue": 1}
    ]
    fake_engine.get_caught_contradictions.return_value = [
        {"id": 10, "clue_name": "Kasa Anahtarı", "explanation": "Şifre zorlanmamış."}
    ]

    ui = NotebookUI(engine=fake_engine)

    assert ui._fetch_collected_clues(None) == []
    assert ui._fetch_caught_contradictions(None) == []

    clues = ui._fetch_collected_clues(3)
    contradictions = ui._fetch_caught_contradictions(3)

    assert len(clues) == 1
    assert clues[0]["name"] == "Kasa Anahtarı"
    assert len(contradictions) == 1
    assert contradictions[0]["clue_name"] == "Kasa Anahtarı"


def test_get_room_map_handles_engine_error_gracefully(monkeypatch):
    def _broken_rooms():
        raise sqlite3.OperationalError("Veritabanı bağlantı hatası")

    monkeypatch.setattr(notebook_mod.clue_engine, "get_rooms", _broken_rooms)
    assert NotebookUI()._get_room_map() == {}


def test_render_notebook_escapes_html_and_renders_sections(monkeypatch):
    fake_st = _setup_mock_streamlit(monkeypatch, session_id=1)

    fake_engine = MagicMock()
    fake_engine.get_collected_clues.return_value = [
        {
            "id": 1,
            "name": "<script>alert('xss')</script>",
            "description": "Şüpheli not",
            "clue_type": "document",
            "is_key_clue": True,
            "room_name": "Çalışma Odası",
        }
    ]
    fake_engine.get_caught_contradictions.return_value = [
        {
            "statement_content": "Gece hiç kahve yapmadım.",
            "clue_name": "Saat Çizelgesi",
            "explanation": "23.00 servis kaydı ifadeyi çürütüyor.",
        }
    ]

    ui = NotebookUI(engine=fake_engine)
    ui.render(session_id=1)

    rendered_html = "\n".join(
        call.args[0] for call in fake_st.markdown.call_args_list if call.args
    )

    assert "DEDEKTİF NOT DEFTERİ" in rendered_html
    assert "YAKALANAN ÇELİŞKİLER" in rendered_html
    assert "<script>" not in rendered_html
    assert "&lt;script&gt;" in rendered_html


def test_render_notebook_alias_matches_main_function():
    assert render_notebook_view is render_notebook


def test_integration_notebook_with_seeded_db(fresh_db):
    """Gerçek db ve engine katmanlarıyla not defteri veri akışını doğrular."""
    ui = NotebookUI()
    room_map = ui._get_room_map()

    assert isinstance(room_map, dict)
    assert len(room_map) > 0
    assert ui._fetch_collected_clues(99999) == []
    assert ui._fetch_caught_contradictions(99999) == []


def test_clue_card_without_optional_badges_has_no_blank_lines(monkeypatch):
    """Anahtar ipucu / oda rozeti yokken boş satır kalırsa Markdown kartı kod bloğu gösterir."""
    fake_st = _setup_mock_streamlit(monkeypatch, session_id=1)
    ui = NotebookUI(engine=MagicMock())

    ui._render_single_clue_card(
        {"id": 7, "name": "Kulis Görevlisinin İfadesi", "description": "Saat 21.15'te başladı.",
         "clue_type": "witness", "is_key_clue": False},
        room_map={},
    )

    card = next(c.args[0] for c in fake_st.markdown.call_args_list if "nb-clue-desc" in c.args[0])
    lines = card.splitlines()
    assert all(line.strip() for line in lines)
    assert not any(line.startswith(" ") for line in lines)  # girintili satır = kod bloğu
