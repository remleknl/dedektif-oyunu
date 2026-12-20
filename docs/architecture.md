# Mimari Tasarım ve Katman Genel Bakışı

Bu belge, `remleknl/dedektif-oyunu` projesinin mevcut klasör yapısını, katman sorumluluklarını, güvenlik sınırlarını ve temel veri akışını özetler.

## Katmanlar
- `app.py`: Giriş noktası ve sayfa yönlendirme (`home` / `game` / `end`), query parametreleriyle oturum ve delil dönüşü
- `ui/`: Streamlit görünümleri (`start_view.py`, `room_view.py`, `suspect_view.py`, `notebook.py`, `accusation_view.py`, `end_view.py`, `game_guide.py`, `title_view.py`, `theme.py`)
- `engine/`: Oyun mantığı (`clue_engine.py`, `contradiction.py`, `interrogation.py`, `session.py`)
- `db/`: SQLite erişimi ve kimlik doğrulama (`db.py`, `auth.py`, `schema.sql`, `seed.sql`, `data/game.db`)
- `assets/`: Senaryo odaları, ipuçları ve ambiyans için statik medya dosyaları (`ui/theme.py` üzerinden güvenli yol doğrulamasıyla okunur)
- `tests/`: İzole geçici veritabanı (`fresh_db`) kullanan `pytest` testleri (`test_app_flow.py`, `test_engine.py`, `test_game_guide.py`, `test_hard_scenario.py`, `test_notebook.py`, `test_security_validation.py`)
- `docs/`: Dokümantasyon (`architecture.md`, `kod-kalitesi.md`, `ai-log.md`)
- `.github/workflows/`: Otomatik test (`tests.yml`) ve kalite/güvenlik (`quality.yml`) iş akışları

## Güvenlik Sınırları (OWASP)
- **`ui/theme.py`:** `_safe_asset_path` ile path traversal engeli, `_HEX_COLOR_RE` ile renk doğrulaması ve `mugshot_svg` içinde güvenli kırpma/HTML escape sırası.
- **`db/auth.py`:** Zamanlama saldırılarına karşı `_DUMMY_HASH` doğrulaması, eski 100.000 turlu hash'lerin başarılı girişte otomatik **600.000 turlu** PBKDF2'ye yükseltilmesi, sıfırlama kodlarının varsayılan olarak gizlenmesi, **5 hatalı denemede** kod iptali ve `_safe_log_id` ile log injection maskeleme.

## Veri Akışı
- **Oyuncu -> `app.py` (router)** -> oturum/kimlik kontrolü için `db/auth.py`, sayfa çizimi için `ui/*`
- **`ui/*`** -> oyun kuralları için `engine/*`, görsel/medya için `ui/theme.py` -> `assets/`
- **`engine/*` ve `db/auth.py`** -> parametreli SQL sorguları ile `db/db.py` -> SQLite (`data/game.db`)

```mermaid
flowchart TD
    U[Oyuncu / Tarayıcı] --> APP[app.py]
    APP --> UI[ui/ - Streamlit Görünümleri]
    APP --> AUTH[db/auth.py - Kimlik & OWASP]
    UI --> THEME[ui/theme.py - XSS & Path Kontrolü]
    THEME --> ASSETS[(assets/)]
    UI --> ENG[engine/ - Oyun Mantığı]
    UI --> DB[db/db.py]
    ENG --> DB
    AUTH --> SQLITE[(data/game.db)]
    DB --> SQLITE
```
