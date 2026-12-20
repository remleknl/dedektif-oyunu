from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from db import db
from ui import accusation_view


class _FakeSessionState(dict):
    def __getattr__(self, name):
        return self[name]

    def __setattr__(self, name, value):
        self[name] = value


def _setup_temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test_game.db")
    db.init_db(seed=True)


def test_accuse_invalid_session_raises(tmp_path, monkeypatch):
    _setup_temp_db(tmp_path, monkeypatch)
    with pytest.raises(ValueError, match=r"Geçersiz oyun oturumu\."):
        db.accuse(session_id=999999, suspect_id=1)


def test_accuse_already_finished_session_raises(tmp_path, monkeypatch):
    _setup_temp_db(tmp_path, monkeypatch)
    session_id = db.create_session("Dedektif", "easy_karaca")
    suspects = db.get_all_suspects("easy_karaca")
    db.accuse(session_id, suspects[0]["id"])

    with pytest.raises(ValueError, match=r"Bu oyun zaten sonuçlandı\."):
        db.accuse(session_id, suspects[0]["id"])


def test_accuse_missing_or_wrong_scenario_suspect_raises(tmp_path, monkeypatch):
    _setup_temp_db(tmp_path, monkeypatch)
    session_id = db.create_session("Dedektif", "easy_karaca")

    with pytest.raises(ValueError, match=r"Seçilen şüpheli bu vakaya ait değil\."):
        db.accuse(session_id, suspect_id=999999)

    other_suspects = db.get_all_suspects("medium_vaka")
    with pytest.raises(ValueError, match=r"Seçilen şüpheli bu vakaya ait değil\."):
        db.accuse(session_id, suspect_id=other_suspects[0]["id"])


def test_accuse_race_condition_rowcount_zero_raises(tmp_path, monkeypatch):
    _setup_temp_db(tmp_path, monkeypatch)
    session_id = db.create_session("Dedektif", "easy_karaca")
    suspects = db.get_all_suspects("easy_karaca")
    session_row = db.get_session(session_id)
    suspect_row = suspects[0]

    fake_conn = MagicMock()
    fake_conn.__enter__.return_value = fake_conn
    fake_conn.execute.return_value = SimpleNamespace(rowcount=0)

    monkeypatch.setattr(db, "get_session", lambda _sid: session_row)
    monkeypatch.setattr(db, "get_suspect", lambda _id: suspect_row)
    with (
        patch.object(db, "get_connection", return_value=fake_conn),
        pytest.raises(ValueError, match=r"Bu oyun zaten sonuçlandı\."),
    ):
        db.accuse(session_id, suspect_row["id"])


def test_show_accusation_handles_value_error(monkeypatch):
    fake_ctx = MagicMock()
    fake_ctx.__enter__.return_value = fake_ctx
    fake_ctx.__exit__.return_value = False

    fake_st = MagicMock()
    fake_st.session_state = _FakeSessionState(
        session_id=1,
        accused_suspect_id=1,
    )
    fake_st.container.return_value = fake_ctx
    fake_st.columns.side_effect = lambda spec, **_kw: [
        fake_ctx for _ in range(spec if isinstance(spec, int) else len(spec))
    ]
    fake_st.button.side_effect = lambda _label, key=None, **_kw: key == "accuse_btn"

    monkeypatch.setattr(accusation_view, "st", fake_st)
    monkeypatch.setattr(
        accusation_view.db,
        "get_session",
        lambda _sid: {"status": "active", "scenario_key": "easy_karaca"},
    )
    monkeypatch.setattr(
        accusation_view.db,
        "get_all_suspects",
        lambda _sk: [{"id": 1, "name": "Test Şüpheli", "alibi": "Evdeydi"}],
    )
    monkeypatch.setattr(accusation_view, "raw_html", lambda _html: None)
    monkeypatch.setattr(accusation_view, "mugshot_svg", lambda _n, _i: "<svg/>")
    monkeypatch.setattr(
        accusation_view,
        "finish_game",
        MagicMock(side_effect=ValueError("Bu oyun zaten sonuçlandı.")),
    )

    accusation_view.show_accusation()

    fake_st.error.assert_called_once_with("Bu oyun zaten sonuçlandı.")
    fake_st.rerun.assert_not_called()
