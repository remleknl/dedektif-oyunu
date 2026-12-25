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


def test_after_clue_statement_unlocks_only_after_lie_is_caught(fresh_db):
    sid = session.start_game("Test")
    before = {s["id"] for s in interrogation.get_available_statements(sid, BANU)}
    clue_engine.collect_clue(sid, 5)  # Saat Çizelgesi
    collected_only = {s["id"] for s in interrogation.get_available_statements(sid, BANU)}
    assert contradiction.confront(sid, statement_id=1, clue_id=5) is not None
    after = {s["id"] for s in interrogation.get_available_statements(sid, BANU)}
    assert before == {1}
    assert collected_only == {1}  # delili toplamak yetmez
    assert after == {1, 2}


def test_wrong_clue_does_not_unlock_statement(fresh_db):
    sid = session.start_game("Test")
    for clue_id in (1, 5):
        clue_engine.collect_clue(sid, clue_id)
    assert contradiction.confront(sid, statement_id=1, clue_id=1) is None
    assert {s["id"] for s in interrogation.get_available_statements(sid, BANU)} == {1}


def test_collect_clue_is_idempotent(fresh_db):
    sid = session.start_game("Test")
    clue_engine.collect_clue(sid, 1)
    clue_engine.collect_clue(sid, 1)
    assert [c["id"] for c in clue_engine.get_collected_clues(sid)] == [1]


def test_confront_with_right_clue_catches_contradiction(fresh_db):
    sid = session.start_game("Test")
    result = contradiction.confront(sid, statement_id=1, clue_id=5)
    assert result is not None
    assert "23.00" in result["explanation"]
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
        assert not ok
        assert "kullanıcı adı" in msg.lower()
        user, _ = auth.login_user(conn, "D@ORNEK.COM", "Sifre123")
        assert user
        assert user["username"] == "dedektif"
        assert auth.login_user(conn, "dedektif", "yanlis")[0] is None


def test_password_reset_code_single_use(fresh_db, monkeypatch):
    monkeypatch.setenv("ALLOW_DEBUG_RESET_CODE", "1")
    with db.get_connection() as conn:
        auth.register_user(conn, "dedektif", "d@ornek.com", "Sifre123")
        code, _ = auth.create_reset_code(conn, "d@ornek.com")
        assert code
        assert len(code) == 6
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
        assert resumed
        assert again == first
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


# ── OWASP sertleştirme testleri ──────────────────────────────────────────────

def test_safe_log_id_masks_and_strips_newlines():
    assert auth._safe_log_id("dedektif@ornek.com\r\n") == "de***@ornek.com"
    assert auth._safe_log_id("ab@ornek.com") == "***@ornek.com"
    assert auth._safe_log_id("kullanici\n") == "ku***"
    assert auth._safe_log_id("a") == "***"


def test_login_nonexistent_user_and_legacy_rehash(fresh_db):
    with db.get_connection() as conn:
        # Kayıtsız kullanıcı (dummy hash / timing attack dalı)
        assert auth.login_user(conn, "yok@ornek.com", "Sifre123")[0] is None

        # Eski 100.000 turlu hash ile kayıtlı kullanıcı oluştur
        legacy_hash = auth._hash_password(
            "Sifre123", iterations=auth._LEGACY_PBKDF2_ITERATIONS
        )
        conn.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            ("eskiuser", "eski@ornek.com", legacy_hash),
        )
        conn.commit()

        # Giriş başarılı olmalı ve hash otomatik 600.000 tura yükseltilmeli
        user, _ = auth.login_user(conn, "eski@ornek.com", "Sifre123")
        assert user
        assert user["username"] == "eskiuser"

        new_hash = conn.execute(
            "SELECT password_hash FROM users WHERE id = ?", (user["id"],)
        ).fetchone()["password_hash"]
        assert new_hash != legacy_hash


def test_create_reset_code_hides_code_by_default(fresh_db, monkeypatch):
    monkeypatch.delenv("ALLOW_DEBUG_RESET_CODE", raising=False)
    with db.get_connection() as conn:
        auth.register_user(conn, "dedektif", "d@ornek.com", "Sifre123")
        code, _ = auth.create_reset_code(conn, "d@ornek.com")
        assert code is None


def test_theme_path_traversal_and_invalid_tint():
    from ui import theme

    assert theme.asset_path("") is None
    assert theme.asset_path("../db/schema.sql") is None
    assert theme.asset_b64("../.env") == ""

    svg = theme.mugshot_svg("Şüpheli <X>", number=1, tint="javascript:alert(1)")
    assert "javascript:" not in svg
    assert "&lt;X&gt;" in svg


def test_auth_edge_cases_and_brute_force_lockout(fresh_db, monkeypatch):
    # Bozuk hash formatı çökmeden False dönmeli
    assert not auth._verify_password("Sifre123", "bozuk-hash-formatsiz")

    # Şifre kuralları
    assert not auth.validate_password("Kisa1")[0]
    assert not auth.validate_password("kucukharf1")[0]
    assert not auth.validate_password("BUYUKHARF1")[0]
    assert not auth.validate_password("RakamsizSifre")[0]

    with db.get_connection() as conn:
        # Kayıt doğrulamaları ve e-posta çakışması
        assert not auth.register_user(conn, "ab", "a@b.com", "Sifre123")[0]
        assert not auth.register_user(conn, "abc", "gecersiz-mail", "Sifre123")[0]
        assert not auth.register_user(conn, "abc", "a@b.com", "zayif")[0]
        assert auth.register_user(conn, "dedektif", "d@ornek.com", "Sifre123")[0]
        assert not auth.register_user(conn, "baska", "d@ornek.com", "Sifre123")[0]

        # Kayıtsız e-posta ile sıfırlama talebi (genel mesaj dönmeli)
        code, msg = auth.create_reset_code(conn, "yok@ornek.com")
        assert code is None
        assert "kayıtlıysa" in msg.lower()

        # 5 hatalı sıfırlama denemesi sonrası kod iptal edilmeli
        monkeypatch.setenv("ALLOW_DEBUG_RESET_CODE", "1")
        valid_code, _ = auth.create_reset_code(conn, "d@ornek.com")
        assert valid_code
        for _ in range(auth._MAX_RESET_ATTEMPTS):
            ok, _ = auth.reset_password_with_code(conn, "d@ornek.com", "000000", "Yeni1234")
            assert not ok
        # Limit dolduktan sonra yeni kod istenmeden doğru kod bile kabul edilmemeli
        assert not auth.reset_password_with_code(conn, "d@ornek.com", valid_code, "Yeni1234")[0]

        # Süresi dolmuş ve silinmiş kullanıcı token'ları reddedilmeli
        uid = auth.login_user(conn, "dedektif", "Sifre123")[0]["id"]
        token = auth.issue_login_token(uid)
        auth._LOGIN_TOKENS[token] = (uid, auth._utc_now() - auth.timedelta(seconds=1))
        assert auth.resolve_login_token(conn, token) is None

        auth.revoke_user_tokens(uid)


def test_send_reset_email_success_and_failure(fresh_db, monkeypatch):
    monkeypatch.setenv("SMTP_USER", "test@ornek.com")
    monkeypatch.setenv("SMTP_PASS", "test-pass")
    monkeypatch.setenv("ALLOW_DEBUG_RESET_CODE", "1")

    class _FakeSMTP:
        should_fail = False

        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def starttls(self, context=None):
            pass

        def login(self, user, password):
            pass

        def send_message(self, msg):
            if self.should_fail:
                raise RuntimeError("SMTP error")

    monkeypatch.setattr(auth.smtplib, "SMTP", _FakeSMTP)

    with db.get_connection() as conn:
        auth.register_user(conn, "dedektif", "d@ornek.com", "Sifre123")
        # Başarılı gönderim dalı
        _FakeSMTP.should_fail = False
        code, msg = auth.create_reset_code(conn, "d@ornek.com")
        assert code
        assert "gönderilmiştir" in msg.lower()

        # Hatalı gönderim dalı
        _FakeSMTP.should_fail = True
        code, msg = auth.create_reset_code(conn, "d@ornek.com")
        assert code
        assert "gönderilemedi" in msg.lower()
