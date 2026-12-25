"""Zor senaryo (Apeiron'un Nefesi), uç durumlar (edge cases) ve puanlama kapsam testleri."""
from pathlib import Path

import pytest

from db import db
from engine import clue_engine, contradiction, interrogation, session
from ui.end_view import RANKS, SCENARIO_EPILOGUES, _killer_name, score
from ui.game_guide import _scenario_totals, guidance_mode, next_step

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

# Zor senaryo sabitleri (hard_vaka)
ELIAS = 8       # Gerçek katil
BLACKWOOD = 9   # Yem
GRAVES = 10     # Yem
BEATRICE = 11   # Yem


# ── 1. Veri Bütünlüğü ve Asset Doğrulama Testleri ─────────────────────────────

def test_hard_scenario_metadata_and_counts(fresh_db):
    scenario = db.get_scenario_by_slug("hard_vaka")
    assert scenario is not None
    assert scenario["level"] == "ZOR"
    assert scenario["title"] == "Apeiron'un Nefesi"
    assert scenario["is_ready"] == 1

    total_clues, total_contradictions = _scenario_totals("hard_vaka")
    assert total_clues == 10
    assert total_contradictions == 5


def test_hard_scenario_exactly_one_killer(fresh_db):
    suspects = db.get_all_suspects("hard_vaka")
    assert len(suspects) == 4
    killers = [s for s in suspects if s["is_killer"] == 1]
    assert [k["name"] for k in killers] == ["Elias Vance"]
    assert _killer_name("hard_vaka") == "Elias Vance"


def test_hard_scenario_coordinates_and_key_clues_valid(fresh_db):
    rooms = clue_engine.get_rooms("hard_vaka")
    assert len(rooms) == 4

    with db.get_connection() as conn:
        all_clues = conn.execute(
            "SELECT * FROM clues WHERE room_id IN (8, 9, 10, 11)"
        ).fetchall()

    assert len(all_clues) == 10
    key_clues = [c for c in all_clues if c["is_key_clue"] == 1]
    assert len(key_clues) == 6

    for c in all_clues:
        assert 0 <= c["pos_top"] <= 100
        assert 0 <= c["pos_left"] <= 100
        assert c["clue_type"] in {"physical", "document", "witness"}


def test_hard_scenario_image_assets_exist_on_disk(fresh_db):
    """Zor senaryodaki kapak, oda, ambiyans sesleri ve delil görsellerinin assets/ klasöründe var olduğunu doğrular."""
    scenario = db.get_scenario_by_slug("hard_vaka")
    assert (ASSETS_DIR / scenario["cover_image"]).is_file()

    rooms = clue_engine.get_rooms("hard_vaka")
    for room in rooms:
        assert (ASSETS_DIR / room["image_path"]).is_file()
        assert (ASSETS_DIR / room["ambient_path"]).is_file()

    with db.get_connection() as conn:
        all_clues = conn.execute(
            "SELECT image_path FROM clues WHERE room_id IN (8, 9, 10, 11)"
        ).fetchall()

    for clue in all_clues:
        assert (ASSETS_DIR / clue["image_path"]).is_file()


# ── 2. İfade Kilitleri ve Çelişki Akışı Testleri ──────────────────────────────

@pytest.mark.parametrize(
    ("suspect_id", "initial_stmt_id", "unlocked_stmt_id", "trigger_clue_id"),
    [
        (ELIAS, 13, 14, 18),      # Yaylı kapan taslağı -> Elias'ın 2. ifadesini açar
        (BLACKWOOD, 15, 16, 23),  # Kırık kil çömlek -> Blackwood'un itirafını açar
        (GRAVES, 17, 18, 21),     # Boş rozet kutusu -> Graves'in savunmasını açar
        (BEATRICE, 19, 20, 20),   # Sahte pasaport -> Beatrice'in kaçış itirafını açar
    ],
)
def test_hard_scenario_after_clue_unlocks_for_all_suspects(
    fresh_db, suspect_id, initial_stmt_id, unlocked_stmt_id, trigger_clue_id
):
    sid = session.start_game("Dedektif")

    before = {s["id"] for s in interrogation.get_available_statements(sid, suspect_id)}
    assert before == {initial_stmt_id}

    clue_engine.collect_clue(sid, trigger_clue_id)
    collected_only = {s["id"] for s in interrogation.get_available_statements(sid, suspect_id)}
    assert collected_only == {initial_stmt_id}  # delili toplamak yetmez, yalanı çürütmek gerek

    assert contradiction.confront(sid, statement_id=initial_stmt_id, clue_id=trigger_clue_id) is not None
    after = {s["id"] for s in interrogation.get_available_statements(sid, suspect_id)}
    assert after == {initial_stmt_id, unlocked_stmt_id}


def test_hard_scenario_all_five_contradictions_catchable(fresh_db):
    sid = session.start_game("Dedektif")

    pairs = [
        (13, 18),  # Elias ilk ifade vs kapan taslağı
        (14, 23),  # Elias ikinci ifade vs kırık kil çömlek
        (15, 23),  # Blackwood ilk ifade vs kırık kil çömlek
        (17, 21),  # Graves ilk ifade vs boş rozet kutusu
        (19, 20),  # Beatrice ilk ifade vs sahte pasaport
    ]

    for clue_id in {18, 20, 21, 23}:
        clue_engine.collect_clue(sid, clue_id)

    for stmt_id, clue_id in pairs:
        res = contradiction.confront(sid, statement_id=stmt_id, clue_id=clue_id)
        assert res is not None
        assert len(res["explanation"]) > 10

    caught = contradiction.get_caught_contradictions(sid)
    assert len(caught) == 5


# ── 3. Uç Durumlar (Edge Cases) ve Hata Toleransı ─────────────────────────────

def test_confront_same_contradiction_twice_does_not_duplicate(fresh_db):
    sid = session.start_game("Dedektif")
    clue_engine.collect_clue(sid, 18)

    first = contradiction.confront(sid, statement_id=13, clue_id=18)
    second = contradiction.confront(sid, statement_id=13, clue_id=18)

    assert first is not None
    assert second is not None
    assert len(contradiction.get_caught_contradictions(sid)) == 1


def test_confront_with_nonexistent_ids_returns_none_safely(fresh_db):
    sid = session.start_game("Dedektif")
    assert contradiction.confront(sid, statement_id=99999, clue_id=18) is None
    assert contradiction.confront(sid, statement_id=13, clue_id=99999) is None
    assert contradiction.get_caught_contradictions(sid) == []


def test_get_available_statements_for_invalid_suspect_returns_empty(fresh_db):
    sid = session.start_game("Dedektif")
    assert interrogation.get_available_statements(sid, suspect_id=99999) == []


def test_hard_scenario_accuse_outcomes(fresh_db):
    # Doğru katil: Elias Vance -> kazanır
    hard_scenario = db.get_suspect(ELIAS)["scenario_key"]
    win_sid = db.create_session("Dedektif", scenario_key=hard_scenario)
    assert session.finish_game(win_sid, ELIAS) is True
    win_row = db.get_session(win_sid)
    assert win_row["status"] == "won"
    assert win_row["accusation_suspect_id"] == ELIAS

    # Masum şüpheliler (yemler) -> kaybeder
    for innocent_id in (BLACKWOOD, GRAVES, BEATRICE):
        lose_sid = db.create_session("Dedektif", scenario_key=hard_scenario)
        assert session.finish_game(lose_sid, innocent_id) is False
        lose_row = db.get_session(lose_sid)
        assert lose_row["status"] == "lost"
        assert lose_row["accusation_suspect_id"] == innocent_id


# ── 4. Puanlama (Yıldız / Rütbe) ve Zorluk Rehberliği Sınır Testleri ───────────

@pytest.mark.parametrize(
    ("is_won", "clues", "total_clues", "caught", "total_caught", "expected_stars", "expected_rank"),
    [
        (False, 10, 10, 5, 5, 0, "ÇAYLAK"),       # Kaybeden her zaman 0 yıldız alır
        (True, 3, 10, 1, 5, 1, "DEDEKTİF"),       # Sadece doğru suçlama -> 1 yıldız
        (True, 10, 10, 2, 5, 2, "KOMİSER"),       # Tüm deliller tamam, çelişkiler eksik -> 2 yıldız
        (True, 4, 10, 5, 5, 2, "KOMİSER"),        # Tüm çelişkiler tamam, deliller eksik -> 2 yıldız
        (True, 10, 10, 5, 5, 3, "BAŞKOMİSER"),    # Her şey eksiksiz -> 3 yıldız
    ],
)
def test_score_and_rank_boundaries(
    is_won, clues, total_clues, caught, total_caught, expected_stars, expected_rank
):
    stars = score(is_won, clues, total_clues, caught, total_caught)
    assert stars == expected_stars
    assert RANKS[stars] == expected_rank


def test_hard_scenario_epilogue_and_no_guidance_mode(fresh_db):
    assert guidance_mode("hard_vaka") == "none"
    assert "hard_vaka" in SCENARIO_EPILOGUES
    assert "Elias Vance" in SCENARIO_EPILOGUES["hard_vaka"]

    sid = session.start_game("Dedektif")
    # none modunda next_step çağrılsa dahi hiçbir delil ipucu sızdırılmaz
    step, _ = next_step(sid, "hard_vaka", mode="none")
    assert step == "room"
