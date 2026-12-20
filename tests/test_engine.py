import sqlite3

from db import auth, db
from engine import clue_engine, contradiction, interrogation, session

BANU, AYLIN, MURAT = 1, 2, 3


def test_seed_loaded(fresh_db):
    slugs = [r["slug"] for r in db.get_scenarios()]
    assert slugs == ["easy_karaca", "medium_vaka", "hard_vaka"]
    assert len(clue_engine.get_rooms("easy_karaca")) == 3
    assert [s["name"] for s in interrogation.get_suspects("easy_karaca")] == [
        "Banu Tekin", "Aylin Karaca", "Murat Çelik",
    ]
    assert len(interrogation.get_suspects("medium_vaka")) == 4
    assert len(clue_engine.get_rooms("medium_vaka")) == 4
    assert len(interrogation.get_suspects("hard_vaka")) == 4
    assert len(clue_engine.get_rooms("hard_vaka")) == 4


def test_scenario_filter_excludes_other_scenarios(fresh_db):
    assert interrogation.get_suspects("nonexistent_vaka") == []
    assert clue_engine.get_rooms("nonexistent_vaka") == []


def test_exactly_one_killer_and_it_is_banu(fresh_db):
    killers = [s for s in db.get_all_suspects("easy_karaca") if s["is_killer"]]
    assert [k["name"] for k in killers] == ["Banu Tekin"]


def test_after_clue_statement_unlocks_when_clue_collected(fresh_db):
    sid = session.start_game("Test")
    before = {s["id"] for s in interrogation.get_available_statements(sid, BANU)}
    clue_engine.collect_clue(sid, 5)  # Saat Çizelgesi
    after = {s["id"] for s in interrogation.get_available_statements(sid, BANU)}
    assert before == {1}
    assert after == {1, 2}


def test_collect_clue_is_idempotent(fresh_db):
    sid = session.start_game("Test")
    clue_engine.collect_clue(sid, 1)
    clue_engine.collect_clue(sid, 1)
    assert [c["id"] for c in clue_engine.get_collected_clues(sid)] == [1]


def test_confront_with_right_clue_catches_contradiction(fresh_db):
    sid = session.start_game("Test")
    result = contradiction.confront(sid, statement_id=1, clue_id=5)
    assert result is not None and "23.00" in result["explanation"]
    caught = contradiction.get_caught_contradictions(sid)
    assert [c["clue_name"] for c in caught] == ["Saat Çizelgesi"]


def test_confront_with_wrong_clue_returns_none(fresh_db):
    sid = session.start_game("Test")
    assert contradiction.confront(sid, statement_id=1, clue_id=1) is None
    assert contradiction.get_caught_contradictions(sid) == []


def test_every_contradiction_is_reachable(fresh_db):
    """Her çelişkinin ipucu bir odada bulunabilir ve ifadesi bir lie olmalı."""
    with db.get_connection() as conn:
        rows = conn.execute(
            """SELECT c.id, s.is_lie, cl.room_id FROM contradictions c
               JOIN statements s ON s.id = c.statement_id
               JOIN clues cl ON cl.id = c.clue_id"""
        ).fetchall()
    assert rows
    for row in rows:
        assert row["is_lie"] == 1
        assert db.get_room(row["room_id"]) is not None


def test_accuse_killer_wins_others_lose(fresh_db):
    sid = session.start_game("Test")
    assert session.finish_game(sid, BANU) is True
    assert db.get_session(sid)["status"] == "won"

    for innocent in (AYLIN, MURAT):
        sid = session.start_game("Test")
        assert session.finish_game(sid, innocent) is False
        assert db.get_session(sid)["status"] == "lost"


def test_old_schema_database_is_rebuilt(tmp_path, monkeypatch):
    """Şema sürümü eski bir game.db açılışta çökmeden yeniden kurulmalı."""
    path = tmp_path / "game.db"
    old = sqlite3.connect(path)
    old.executescript(
        """CREATE TABLE rooms (id INTEGER PRIMARY KEY, name TEXT, description TEXT);
           INSERT INTO rooms VALUES (1, 'Eski Oda', 'eski');"""
    )
    old.commit()
    old.close()

    monkeypatch.setattr(db, "DB_PATH", path)
    db.init_db(seed=True)
    assert next(r["name"] for r in db.get_rooms_by_scenario("easy_karaca")).startswith("Çalışma")
    with db.get_connection() as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == db.SCHEMA_VERSION


# ── Kullanıcı hesapları ───────────────────────────────────────────────────────

def test_register_login_and_duplicate(fresh_db):
    with db.get_connection() as conn:
        assert auth.register_user(conn, "dedektif", "d@ornek.com", "Sifre123")[0]
        ok, msg = auth.register_user(conn, "dedektif", "x@ornek.com", "Sifre123")
        assert not ok and "kullanıcı adı" in msg.lower()
        user, _ = auth.login_user(conn, "D@ORNEK.COM", "Sifre123")
        assert user and user["username"] == "dedektif"
        assert auth.login_user(conn, "dedektif", "yanlis")[0] is None


def test_password_reset_code_single_use(fresh_db, monkeypatch):
    monkeypatch.setenv("ALLOW_DEBUG_RESET_CODE", "1")
    with db.get_connection() as conn:
        auth.register_user(conn, "dedektif", "d@ornek.com", "Sifre123")
        code, _ = auth.create_reset_code(conn, "d@ornek.com")
        assert code and len(code) == 6
        assert auth.reset_password_with_code(conn, "d@ornek.com", code, "Yeni1234")[0]
        assert not auth.reset_password_with_code(conn, "d@ornek.com", code, "Baska123")[0]
        assert auth.login_user(conn, "dedektif", "Yeni1234")[0]


def test_resume_and_restart_session(fresh_db):
    with db.get_connection() as conn:
        auth.register_user(conn, "dedektif", "d@ornek.com", "Sifre123")
        uid = auth.login_user(conn, "dedektif", "Sifre123")[0]["id"]
        assert not auth.has_active_session(conn, uid, "easy_karaca")
        first, resumed = auth.get_or_create_user_session(conn, uid, "dedektif", "easy_karaca")
        assert not resumed
        again, resumed = auth.get_or_create_user_session(conn, uid, "dedektif", "easy_karaca")
        assert resumed and again == first
        restarted = auth.restart_user_session(conn, uid, "dedektif", "easy_karaca")
        assert restarted != first


def test_login_token_roundtrip_and_revoke(fresh_db):
    with db.get_connection() as conn:
        auth.register_user(conn, "dedektif", "d@ornek.com", "Sifre123")
        uid = auth.login_user(conn, "dedektif", "Sifre123")[0]["id"]
        token = auth.issue_login_token(uid)
        assert auth.resolve_login_token(conn, token)["id"] == uid
        assert auth.resolve_login_token(conn, "sahte") is None
        assert auth.resolve_login_token(conn, None) is None
        auth.revoke_login_token(token)
        assert auth.resolve_login_token(conn, token) is None
