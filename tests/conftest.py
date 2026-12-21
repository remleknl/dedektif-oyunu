import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from db import auth, db, env  # noqa: E402


@pytest.fixture(autouse=True)
def _no_local_env_file(tmp_path, monkeypatch):
    """Geliştiricinin kendi .env dosyası (gerçek SMTP bilgileri) testlere karışmasın."""
    monkeypatch.setattr(env, "ENV_PATH", tmp_path / "yok.env")


@pytest.fixture
def fresh_db(tmp_path, monkeypatch):
    """Her test için seed'lenmiş geçici veritabanı; data/game.db'ye dokunmaz."""
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "game.db")
    monkeypatch.setattr(auth, "_LOGIN_TOKENS", {})
    db.init_db(seed=True)
    return tmp_path / "game.db"
