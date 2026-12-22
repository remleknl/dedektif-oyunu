import sqlite3
from typing import Optional

from db import db


def get_suspects(scenario_key: Optional[str] = None) -> list[sqlite3.Row]:
    """Şüphelileri döner; scenario_key verilirse yalnızca o senaryonunkileri."""
    return db.get_all_suspects(scenario_key)


def get_available_statements(session_id: int, suspect_id: int) -> list[sqlite3.Row]:
    """
    Oyuncunun görebileceği ifadeleri döner:
    - trigger_type = 'initial'    → her zaman görünür
    - trigger_type = 'after_clue' → açtığı delil bu şüphelinin yalanına sunulup çelişki
      yakalandığında görünür (yalnızca delili toplamak yetmez)
    'confronted' ifadeleri bu fonksiyondan dönmez; yalnızca çelişki
    yakalandığında engine/contradiction.py tetikler.
    """
    return list(db.get_initial_statements(suspect_id)) + list(db.get_unlocked_statements(session_id, suspect_id))


def interrogate(session_id: int, suspect_id: int, statement_id: int) -> None:
    """Sorgulamayı kaydeder."""
    db.record_interrogation(session_id, suspect_id, statement_id)
