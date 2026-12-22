import hashlib
import sqlite3
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).parent.parent / "data" / "game.db"
SCHEMA  = Path(__file__).parent / "schema.sql"
SEED    = Path(__file__).parent / "seed.sql"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# schema.sql her deÄŸiÅŸtiÄŸinde bir artÄ±rÄ±n. Eski sÃ¼rÃ¼mdeki yerel veritabanÄ±
# (data/game.db) bir sonraki aÃ§Ä±lÄ±ÅŸta silinip yeniden oluÅŸturulur; aksi halde
# CREATE TABLE IF NOT EXISTS yeni sÃ¼tunlarÄ± eklemez ve seed adÄ±mÄ± Ã§Ã¶ker.
SCHEMA_VERSION = 2


def _drop_all_tables(conn: sqlite3.Connection) -> None:
    conn.execute("PRAGMA foreign_keys = OFF")
    tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
    ).fetchall()
    for row in tables:
        conn.execute(f'DROP TABLE IF EXISTS "{row["name"]}"')
    conn.commit()
    conn.execute("PRAGMA foreign_keys = ON")


def init_db(seed: bool = False) -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        if conn.execute("PRAGMA user_version").fetchone()[0] < SCHEMA_VERSION:
            _drop_all_tables(conn)
        # Åema ve seed, repoda sÃ¼rÃ¼mlenen sabit dosyalardÄ±r; kullanÄ±cÄ± girdisi iÃ§ermez.
        # SonarQube S3649 bu yÃ¼zden sonar-project.properties iÃ§inde bu dosya iÃ§in kapatÄ±ldÄ±.
        conn.executescript(SCHEMA.read_text(encoding="utf-8"))
        conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
        if seed:
            _sync_seed(conn)


# seed.sql yeniden yüklenmeden önce çalışır: önce senaryo satırlarına bağlı oyun
# kayıtları, sonra senaryo içeriği silinir (yabancı anahtarlar yüzünden bu sırayla).
# Kullanıcı hesaplarına dokunulmaz. Sayaçlar sıfırlanır ki numaralar her yüklemede
# aynı başlasın (seed.sql senaryolara id vermiyor).
_CLEAR_CONTENT_SQL = """
DELETE FROM session_contradictions;
DELETE FROM session_interrogations;
DELETE FROM session_clues;
DELETE FROM game_sessions;
DELETE FROM contradictions;
DELETE FROM statements;
DELETE FROM clues;
DELETE FROM suspects;
DELETE FROM rooms;
DELETE FROM scenarios;
DELETE FROM sqlite_sequence WHERE name IN (
    'session_contradictions', 'session_interrogations', 'session_clues', 'game_sessions',
    'contradictions', 'statements', 'clues', 'suspects', 'rooms', 'scenarios'
);
"""


def _sync_seed(conn: sqlite3.Connection) -> None:
    """seed.sql değiştiyse senaryo içeriğini yeniden yükler.

    Yüklenen seed.sql'in özeti app_meta tablosunda tutulur. Özet farklıysa (ya da
    veritabanı boşsa) senaryo tabloları boşaltılıp seed.sql yeniden çalıştırılır.
    Eski içeriğe bağlı oyun oturumları da silinir; kullanıcı hesapları korunur.
    """
    seed_sql = SEED.read_text(encoding="utf-8")
    seed_hash = hashlib.sha256(seed_sql.encode("utf-8")).hexdigest()
    row = conn.execute("SELECT value FROM app_meta WHERE key = 'seed_hash'").fetchone()
    has_content = conn.execute("SELECT COUNT(*) FROM scenarios").fetchone()[0] > 0
    if has_content and row is not None and row[0] == seed_hash:
        return

    conn.executescript("BEGIN;\n" + _CLEAR_CONTENT_SQL + seed_sql + "\nCOMMIT;")
    conn.execute(
        "INSERT INTO app_meta (key, value) VALUES ('seed_hash', ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (seed_hash,),
    )
    conn.commit()


# â”€â”€ Senaryolar â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def get_scenarios() -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute("SELECT * FROM scenarios ORDER BY id").fetchall()


def get_scenario_by_slug(slug: str) -> Optional[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM scenarios WHERE slug = ?", (slug,)
        ).fetchone()


# â”€â”€ Odalar â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def get_all_rooms() -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute("SELECT * FROM rooms ORDER BY id").fetchall()


def get_rooms_by_scenario(scenario_key: str) -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM rooms WHERE scenario_key = ? ORDER BY id",
            (scenario_key,),
        ).fetchall()


def get_room(room_id: int) -> Optional[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()


# â”€â”€ Ä°puÃ§larÄ± â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def get_clues_in_room(room_id: int) -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM clues WHERE room_id = ? ORDER BY id", (room_id,)
        ).fetchall()


def get_clue(clue_id: int) -> Optional[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute("SELECT * FROM clues WHERE id = ?", (clue_id,)).fetchone()


# â”€â”€ ÅÃ¼pheliler â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def get_all_suspects(scenario_key: Optional[str] = None) -> list[sqlite3.Row]:
    with get_connection() as conn:
        if scenario_key:
            return conn.execute(
                "SELECT * FROM suspects WHERE scenario_key = ? ORDER BY id",
                (scenario_key,),
            ).fetchall()
        return conn.execute("SELECT * FROM suspects ORDER BY id").fetchall()


def get_suspect(suspect_id: int) -> Optional[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM suspects WHERE id = ?", (suspect_id,)
        ).fetchone()


# â”€â”€ Ä°fadeler â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def get_initial_statements(suspect_id: int) -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM statements WHERE suspect_id = ? AND trigger_type = 'initial'",
            (suspect_id,),
        ).fetchall()


# Delille açılan ifade, açtığı delil aynı şüphelinin bir yalanına sunulup çelişki
# yakalanınca görünür. O delil bu şüphelinin hiçbir yalanını çürütmüyorsa (veri böyle
# kurulmamışsa) ifade kilitli kalmasın diye delilin toplanması yeterli sayılır.
_UNLOCKED_STATEMENTS_SQL = """
SELECT s.* FROM statements s
JOIN suspects su ON su.id = s.suspect_id
WHERE s.trigger_type = 'after_clue' AND {where} AND (
    EXISTS (
        SELECT 1 FROM session_contradictions sc
        JOIN contradictions c ON c.id = sc.contradiction_id
        JOIN statements lie ON lie.id = c.statement_id
        WHERE sc.session_id = :sid AND c.clue_id = s.trigger_clue AND lie.suspect_id = s.suspect_id
    )
    OR (
        NOT EXISTS (
            SELECT 1 FROM contradictions c
            JOIN statements lie ON lie.id = c.statement_id
            WHERE c.clue_id = s.trigger_clue AND lie.suspect_id = s.suspect_id
        )
        AND EXISTS (
            SELECT 1 FROM session_clues cl WHERE cl.session_id = :sid AND cl.clue_id = s.trigger_clue
        )
    )
)
ORDER BY s.id
"""


def get_unlocked_statements(session_id: int, suspect_id: int) -> list[sqlite3.Row]:
    """Oturumda açılmış 'after_clue' ifadeleri (bir şüpheli için)."""
    with get_connection() as conn:
        return conn.execute(
            _UNLOCKED_STATEMENTS_SQL.format(where="s.suspect_id = :suspect"),
            {"sid": session_id, "suspect": suspect_id},
        ).fetchall()


def get_unlocked_statement_ids(session_id: int, scenario_key: str) -> set[int]:
    """Oturumda açılmış 'after_clue' ifadelerinin id'leri (bir senaryo için)."""
    with get_connection() as conn:
        rows = conn.execute(
            _UNLOCKED_STATEMENTS_SQL.format(where="su.scenario_key = :scenario"),
            {"sid": session_id, "scenario": scenario_key},
        ).fetchall()
        return {r["id"] for r in rows}


def get_confronted_statements(suspect_id: int) -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM statements WHERE suspect_id = ? AND trigger_type = 'confronted'",
            (suspect_id,),
        ).fetchall()


# â”€â”€ Ã‡eliÅŸkiler â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def get_contradiction(statement_id: int, clue_id: int) -> Optional[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            """SELECT * FROM contradictions
               WHERE statement_id = ? AND clue_id = ?""",
            (statement_id, clue_id),
        ).fetchone()


# â”€â”€ Oyun Oturumu â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def create_session(player_name: str, scenario_key: str = "easy_karaca") -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO game_sessions (player_name, scenario_key) VALUES (?, ?)",
            (player_name, scenario_key),
        )
        return cur.lastrowid


def get_session(session_id: int) -> Optional[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM game_sessions WHERE id = ?", (session_id,)
        ).fetchone()


def collect_clue(session_id: int, clue_id: int) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO session_clues (session_id, clue_id) VALUES (?, ?)",
            (session_id, clue_id),
        )


def get_collected_clue_ids(session_id: int) -> set[int]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT clue_id FROM session_clues WHERE session_id = ?", (session_id,)
        ).fetchall()
        return {r["clue_id"] for r in rows}


def record_interrogation(session_id: int, suspect_id: int, statement_id: int) -> None:
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO session_interrogations (session_id, suspect_id, statement_id)
               VALUES (?, ?, ?)""",
            (session_id, suspect_id, statement_id),
        )


def catch_contradiction(session_id: int, contradiction_id: int) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO session_contradictions (session_id, contradiction_id) VALUES (?, ?)",
            (session_id, contradiction_id),
        )


def get_caught_contradiction_ids(session_id: int) -> set[int]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT contradiction_id FROM session_contradictions WHERE session_id = ?",
            (session_id,),
        ).fetchall()
        return {r["contradiction_id"] for r in rows}


def accuse(session_id: int, suspect_id: int) -> bool:
    """Şüpheliyi suçlar; kazandıysa True döner.

    Geçersiz suçlamalarda ValueError fırlatır:
    oturum yoksa, oturum zaten bitmişse ya da şüpheli bu vakaya ait değilse.
    """
    session = get_session(session_id)
    if session is None:
        raise ValueError("Geçersiz oyun oturumu.")
    if session["status"] != "active":
        raise ValueError("Bu oyun zaten sonuçlandı.")

    suspect = get_suspect(suspect_id)
    if suspect is None or suspect["scenario_key"] != session["scenario_key"]:
        raise ValueError("Seçilen şüpheli bu vakaya ait değil.")

    won = bool(suspect["is_killer"])
    status = "won" if won else "lost"
    with get_connection() as conn:
        # "AND status = 'active'" aynı oturumun iki kez sonuçlanmasını engeller
        cur = conn.execute(
            """UPDATE game_sessions
               SET status = ?, accusation_suspect_id = ?, completed_at = datetime('now')
               WHERE id = ? AND status = 'active'""",
            (status, suspect_id, session_id),
        )
        if cur.rowcount == 0:
            raise ValueError("Bu oyun zaten sonuçlandı.")
    return won
# â”€â”€ Ä°statistik ve YardÄ±mcÄ± Sorgular â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def get_scenario_totals(scenario_key: str) -> tuple[int, int]:
    """Senaryodaki toplam delil ve Ã§eliÅŸki sayÄ±sÄ±nÄ± dÃ¶ndÃ¼rÃ¼r."""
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


def get_scenario_contradictions(scenario_key: str) -> list[sqlite3.Row]:
    """Senaryodaki tÃ¼m Ã§eliÅŸkileri ve tetikleyici ifade bilgilerini dÃ¶ndÃ¼rÃ¼r."""
    with get_connection() as conn:
        return conn.execute(
            """SELECT ct.id, ct.clue_id, ct.statement_id, s.trigger_type, s.trigger_clue
               FROM contradictions ct
               JOIN statements s ON s.id = ct.statement_id
               JOIN suspects su ON su.id = s.suspect_id
               WHERE su.scenario_key = ?""",
            (scenario_key,),
        ).fetchall()


def get_killer_name(scenario_key: str) -> str:
    """Senaryodaki gerÃ§ek katilin adÄ±nÄ± dÃ¶ndÃ¼rÃ¼r."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT name FROM suspects WHERE scenario_key = ? AND is_killer = 1 LIMIT 1",
            (scenario_key,),
        ).fetchone()
    return row["name"] if row else "Bilinmiyor"


def get_interrogation_count(session_id: int) -> int:
    """Oturumdaki toplam delil sunma (sorgu) denemesi sayÄ±sÄ±nÄ± dÃ¶ndÃ¼rÃ¼r."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM session_interrogations WHERE session_id = ?",
            (session_id,),
        ).fetchone()[0]
