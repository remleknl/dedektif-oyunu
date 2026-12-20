# Mimari Tasarım ve Katman Genel Bakışı

Bu belge, `remleknl/dedektif-oyunu` projesinin mevcut klasör yapısını, katman sorumluluklarını ve temel veri akışını özetler.

## Katmanlar
- `app.py`: Giriş noktası ve sayfa yönlendirme (`home` / `game` / `end`), query parametreleriyle oturum ve delil dönüşü
- `ui/`: Streamlit görünümleri (`start_view.py`, `room_view.py`, `suspect_view.py`, `notebook.py`, `accusation_view.py`, `end_view.py`, `game_guide.py`, `title_view.py`, `theme.py`)
- `engine/`: Oyun mantığı (`clue_engine.py`, `contradiction.py`, `interrogation.py`, `session.py`)
- `db/`: SQLite erişimi ve kimlik (`db.py`, `auth.py`, `schema.sql`, `seed.sql`, `data/game.db`)
- `tests/`: `pytest` testleri (`test_app_flow.py`, `test_engine.py`, `test_game_guide.py`, `test_hard_scenario.py`, `test_notebook.py`, `test_security_validation.py`)

## Veri Akışı
- Oyuncu -> `app.py` (router) -> `db/auth.py` & `db/db.py` -> SQLite (`data/game.db`)
- `app.py` -> `ui/*` görünümleri -> `ui/theme.py` & `assets/`
- `ui/*` (mevcut yapıda `room_view.py` / `start_view.py`) -> `db/*` ve `engine/*` (kısmi/dolaylı)

```mermaid
flowchart TD
    U[Oyuncu / Tarayıcı] --> APP[app.py]
    APP --> UI[ui/ - Streamlit Görünümleri]
    APP --> AUTH[db/auth.py]
    UI --> ENG[engine/ - Oyun Mantığı]
    UI --> DB[db/db.py]
    ENG --> DB
    AUTH --> SQLITE[(data/game.db)]
    DB --> SQLITE
```
