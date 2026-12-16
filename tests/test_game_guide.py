"""Sıradaki adım yönlendirmesi (ui.game_guide.next_step)."""
from engine import contradiction
from engine.clue_engine import collect_clue
from engine.session import start_game
from ui.game_guide import guidance_mode, next_step

SCENARIO = "easy_karaca"


def _step(sid):
    return next_step(sid, SCENARIO)[0]


def test_next_step_walks_through_the_case(fresh_db):
    sid = start_game("Test")
    assert _step(sid) == "room"  # henüz delil yok

    collect_clue(sid, 5)  # saat çizelgesi: Banu'nun ilk ifadesini çürütür
    assert _step(sid) == "suspects"

    contradiction.confront(sid, 1, 5)
    assert _step(sid) == "room"  # yakalanacak başka yalan için delil gerekiyor

    collect_clue(sid, 4)  # zehir şişesi: çizelgeyle açılan ikinci ifadeyi çürütür
    assert _step(sid) == "suspects"
    contradiction.confront(sid, 2, 4)

    for clue_id in (1, 2, 3, 6):
        collect_clue(sid, clue_id)
    contradiction.confront(sid, 4, 6)
    assert _step(sid) == "accuse"


def test_hidden_statement_does_not_send_player_to_interrogation(fresh_db):
    sid = start_game("Test")
    collect_clue(sid, 4)  # ifade #2 ancak çizelge (5) bulununca açılır
    assert _step(sid) == "room"


def test_guidance_strength_follows_level(fresh_db):
    assert guidance_mode("easy_karaca") == "full"
    assert guidance_mode("medium_vaka") == "phase"
    assert guidance_mode("hard_vaka") == "none"


def test_phase_mode_does_not_reveal_useful_clue(fresh_db):
    sid = start_game("Test")
    collect_clue(sid, 5)  # tam modda sorguya gönderirdi
    assert next_step(sid, SCENARIO, "phase")[0] == "room"
    for clue_id in (1, 2, 3, 4, 6):
        collect_clue(sid, clue_id)
    assert next_step(sid, SCENARIO, "phase")[0] == "suspects"
