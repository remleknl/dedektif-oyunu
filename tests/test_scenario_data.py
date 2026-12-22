"""Senaryo verisinin oynanabilirliği: her yalan tam olarak bir delille çürütülebilmeli."""
from db import db


def test_every_lie_has_exactly_one_contradiction(fresh_db):
    with db.get_connection() as conn:
        rows = conn.execute(
            """SELECT su.scenario_key, s.id, s.is_lie, COUNT(c.id) AS n
               FROM statements s
               JOIN suspects su ON su.id = s.suspect_id
               LEFT JOIN contradictions c ON c.statement_id = s.id
               GROUP BY s.id"""
        ).fetchall()

    # Çürüten delili olmayan yalan, oyuncuyu kazanılamayan bir sorguya sokar.
    unprovable = [(r["scenario_key"], r["id"]) for r in rows if r["is_lie"] and r["n"] == 0]
    # Çürütülen ifadenin "Delili Sun" alanı kapanır; ikinci delil hiç sunulamaz ve tam puan imkânsızlaşır.
    duplicated = [(r["scenario_key"], r["id"]) for r in rows if r["n"] > 1]
    # Doğru ifade çürütülebiliyorsa veri tutarsız.
    true_but_refuted = [(r["scenario_key"], r["id"]) for r in rows if not r["is_lie"] and r["n"] > 0]

    assert unprovable == []
    assert duplicated == []
    assert true_but_refuted == []


def test_each_scenario_has_one_killer(fresh_db):
    with db.get_connection() as conn:
        rows = conn.execute(
            "SELECT scenario_key, SUM(is_killer) AS k FROM suspects GROUP BY scenario_key"
        ).fetchall()
    assert {r["scenario_key"]: r["k"] for r in rows} == {"easy_karaca": 1, "medium_vaka": 1, "hard_vaka": 1}


def test_after_clue_statements_unlock_by_catching_a_lie(fresh_db):
    """Delille açılan her ifadenin delili, aynı şüphelinin bir yalanını çürütmeli; yoksa ifade
    çelişki yakalanarak açılamaz (yalnızca delil toplanınca açılan yedek kurala düşer)."""
    with db.get_connection() as conn:
        rows = conn.execute(
            """SELECT s.id FROM statements s
               WHERE s.trigger_type = 'after_clue' AND NOT EXISTS (
                   SELECT 1 FROM contradictions c JOIN statements lie ON lie.id = c.statement_id
                   WHERE c.clue_id = s.trigger_clue AND lie.suspect_id = s.suspect_id)"""
        ).fetchall()
    assert [r["id"] for r in rows] == []
