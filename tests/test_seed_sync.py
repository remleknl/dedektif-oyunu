"""seed.sql değişince senaryo içeriğinin açılışta yenilenmesi."""

from db import auth, db


def _titles(conn):
    return [r["title"] for r in conn.execute("SELECT title FROM scenarios ORDER BY id")]


def test_seed_unchanged_keeps_sessions(fresh_db):
    session_id = db.create_session("Dedektif")

    db.init_db(seed=True)

    with db.get_connection() as conn:
        assert conn.execute("SELECT COUNT(*) FROM game_sessions WHERE id = ?", (session_id,)).fetchone()[0] == 1
        assert len(_titles(conn)) == 3


def test_changed_seed_reloads_content_and_keeps_users(fresh_db, tmp_path, monkeypatch):
    with db.get_connection() as conn:
        ok, _ = auth.register_user(conn, "dedektif", "dedektif@example.com", "Guclu.Sifre123")
        assert ok
    db.create_session("Dedektif")

    new_seed = tmp_path / "seed.sql"
    new_seed.write_text(
        db.SEED.read_text(encoding="utf-8").replace("Son Perde: Kırmızı Kadife", "Son Perde: Yeni Başlık"),
        encoding="utf-8",
    )
    monkeypatch.setattr(db, "SEED", new_seed)

    db.init_db(seed=True)

    with db.get_connection() as conn:
        titles = _titles(conn)
        assert "Son Perde: Yeni Başlık" in titles
        assert len(titles) == 3
        assert conn.execute("SELECT COUNT(*) FROM game_sessions").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM users WHERE username = 'dedektif'").fetchone()[0] == 1


def test_old_database_without_seed_hash_is_refreshed(fresh_db):
    # Eski sürümde oluşmuş veritabanı: özet yok, senaryolar "Hazırlanıyor" durumunda.
    with db.get_connection() as conn:
        conn.execute("DELETE FROM app_meta")
        conn.execute("UPDATE scenarios SET title = 'Orta Seviye Vaka (Hazırlanıyor)', is_ready = 0 WHERE id = 2")
        conn.commit()

    db.init_db(seed=True)

    with db.get_connection() as conn:
        row = conn.execute("SELECT title, is_ready FROM scenarios WHERE id = 2").fetchone()
        assert row["title"] == "Son Perde: Kırmızı Kadife"
        assert row["is_ready"] == 1
