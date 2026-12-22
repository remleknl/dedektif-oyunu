"""Streamlit AppTest ile uçtan uca oyun akışı (tarayıcı gerekmez)."""
from streamlit.testing.v1 import AppTest

from db import auth, db
from engine.clue_engine import collect_clue
from engine.contradiction import get_caught_contradictions

from .conftest import ROOT

APP = str(ROOT / "app.py")


def _run(x):
    at = x.run(timeout=30)
    assert not at.exception, [e.message for e in at.exception]
    return at


def _button(at, label):
    for b in at.button:
        if b.label == label:
            return b
    raise AssertionError(f"{label!r} yok; mevcut: {[b.label for b in at.button]}")


def _logged_in_app():
    with db.get_connection() as conn:
        auth.register_user(conn, "dedektif1", "d1@ornek.com", "Sifre123")
    at = _run(AppTest.from_file(APP))
    at.text_input[0].input("dedektif1")
    at.text_input[1].input("Sifre123")
    return _run(_button(at, "Giriş Yap").click())


def _start_game(at):
    """Vakayı başlatır ve brifing ekranını geçer."""
    at = _run(_button(at, "Oyunu Başlat").click())
    at = _run(at.button(key="brief_ok").click())
    return _run(at)  # AppTest, st.rerun() öncesinden kalan öğeleri de listeler


def test_register_from_ui(fresh_db):
    at = _run(AppTest.from_file(APP))
    at.text_input[2].input("yeni_dedektif")
    at.text_input[3].input("yeni@ornek.com")
    at.text_input[4].input("Sifre123")
    at.text_input[5].input("Sifre123")
    at = _run(_button(at, "Profil Oluştur").click())
    assert any("başarıyla" in s.value for s in at.success)


def test_full_game_win(fresh_db):
    at = _logged_in_app()
    assert at.session_state.current_user["username"] == "dedektif1"
    assert _button(at, "Kaldığın Yerden Devam Et").disabled

    at = _start_game(at)
    assert at.session_state.page == "game"
    sid = at.session_state.session_id

    for clue_id in (5, 4, 6):  # delil penceresi (st.dialog) AppTest'te tıklanamıyor
        collect_clue(sid, clue_id)

    at = _run(at.radio(key="game_tab").set_value("🗣️ Sorgu Odası"))
    at = _run(at.selectbox(key="clue_select_1").set_value(5))
    at = _run(at.button(key="confront_btn_1").click())
    assert len(get_caught_contradictions(sid)) == 1

    at = _run(at.radio(key="game_tab").set_value("📓 Not Defteri"))
    assert any("NOT DEFTERİ" in m.value for m in at.markdown)

    at = _run(at.radio(key="game_tab").set_value("⚖️ Suçlama"))
    at = _run(at.button(key="sec_1").click())  # Banu Tekin
    at = _run(_button(at, "Suçla").click())
    assert at.session_state.page == "end"
    assert any("VAKA ÇÖZÜLDÜ" in m.value for m in at.markdown)
    assert any("Gerçek katil: **Banu Tekin**" in m.value for m in at.markdown)

    at = _run(_button(at, "🔄 Yeniden Oyna").click())
    assert at.session_state.page == "home"


def test_wrong_accusation_loses(fresh_db):
    at = _start_game(_logged_in_app())
    at = _run(at.radio(key="game_tab").set_value("⚖️ Suçlama"))
    at = _run(at.button(key="sec_2").click())  # Aylin Karaca
    at = _run(_button(at, "Suçla").click())
    assert any("KATİL KAÇTI" in m.value for m in at.markdown)


def test_resume_button_enabled_after_starting(fresh_db):
    at = _logged_in_app()
    at = _run(_button(at, "Oyunu Başlat").click())
    sid = at.session_state.session_id
    at.session_state.page = "home"
    at = _run(at)
    assert not _button(at, "Kaldığın Yerden Devam Et").disabled
    at = _run(_button(at, "Kaldığın Yerden Devam Et").click())
    assert at.session_state.session_id == sid


def test_clue_link_restores_login_with_token(fresh_db):
    at = _logged_in_app()
    at = _start_game(at)
    token = at.session_state.auth_token

    reloaded = AppTest.from_file(APP)
    reloaded.query_params["clue_id"] = "2"
    reloaded.query_params["t"] = token
    reloaded = _run(reloaded)
    assert reloaded.session_state.current_user["username"] == "dedektif1"
    assert reloaded.session_state.page == "game"


def test_no_auto_login_without_valid_token(fresh_db):
    _logged_in_app()  # veritabanında oturum açmış bir kullanıcı var

    fresh = _run(AppTest.from_file(APP))
    assert not fresh.session_state.current_user

    forged = AppTest.from_file(APP)
    forged.query_params["t"] = "sahte-jeton"
    forged = _run(forged)
    assert not forged.session_state.current_user



def test_brief_screen_before_game(fresh_db):
    at = _run(_button(_logged_in_app(), "Oyunu Başlat").click())
    assert any("VAKA DOSYASI" in m.value for m in at.markdown)
    assert any("Aylin Karaca" in m.value for m in at.markdown)
    assert not at.radio  # oyun alanı brifing geçilmeden açılmaz

    at = _run(_run(at.button(key="brief_ok").click()))
    assert at.radio(key="game_tab").value == "🔎 Olay Yeri"

    at = _run(_run(at.button(key="hud_brief").click()))  # brifing tekrar açılabilir
    assert not at.radio


def test_brief_skipped_when_resuming(fresh_db):
    at = _logged_in_app()
    at = _run(_button(at, "Oyunu Başlat").click())
    collect_clue(at.session_state.session_id, 1)

    resumed = _run(AppTest.from_file(APP))  # yeni tarayıcı oturumu
    resumed.text_input[0].input("dedektif1")
    resumed.text_input[1].input("Sifre123")
    resumed = _run(_button(resumed, "Giriş Yap").click())
    resumed = _run(_button(resumed, "Kaldığın Yerden Devam Et").click())
    assert resumed.radio(key="game_tab")


def test_hud_tracks_clues_and_contradictions(fresh_db):
    at = _start_game(_logged_in_app())
    sid = at.session_state.session_id
    assert any("Delil <b>0/6</b>" in m.value for m in at.markdown)

    collect_clue(sid, 5)
    at = _run(at.radio(key="game_tab").set_value("🗣️ Sorgu Odası"))
    at = _run(at.selectbox(key="clue_select_1").set_value(5))
    at = _run(at.button(key="confront_btn_1").click())
    at = _run(at)
    hud = [m.value for m in at.markdown if "hud-row" in m.value]
    assert any("Delil <b>1/6</b>" in h and "Çelişki <b>1/3</b>" in h for h in hud)


def test_hud_go_button_moves_to_next_section(fresh_db):
    at = _start_game(_logged_in_app())
    assert not any(b.key == "hud_go" for b in at.button)  # zaten Olay Yeri'nde

    collect_clue(at.session_state.session_id, 5)
    at = _run(at)
    assert any("Sıradaki: <strong>🗣️ Sorgu Odası</strong>" in m.value for m in at.markdown)

    at = _run(_run(at.button(key="hud_go").click()))
    assert at.radio(key="game_tab").value == "🗣️ Sorgu Odası"


def test_hud_controls_in_every_section(fresh_db):
    at = _start_game(_logged_in_app())
    for tab in ("🔎 Olay Yeri", "🗣️ Sorgu Odası", "📓 Not Defteri", "⚖️ Suçlama"):
        at = _run(at.radio(key="game_tab").set_value(tab))
        keys = {b.key for b in at.button}
        assert {"hud_brief", "hud_sound", "hud_menu"} <= keys, tab

    at = _run(_run(at.button(key="hud_menu").click()))
    assert at.session_state.page == "home"


def test_wrong_evidence_gets_reply_and_counts(fresh_db):
    at = _start_game(_logged_in_app())
    collect_clue(at.session_state.session_id, 6)  # bot izi, Banu'nun ifadesiyle çelişmez
    at = _run(at.radio(key="game_tab").set_value("🗣️ Sorgu Odası"))
    assert at.button(key="confront_btn_1").disabled  # delil seçilmeden sunulamaz

    at = _run(at.selectbox(key="clue_select_1").set_value(6))
    at = _run(_run(at.button(key="confront_btn_1").click()))
    assert any("bu ifadeyle çelişmiyor" in m.value for m in at.markdown)
    assert at.session_state.fail_count == 1


def test_room_cards_switch_location(fresh_db):
    at = _start_game(_logged_in_app())
    assert at.button(key="room_go_1").disabled  # şu an Çalışma Odası'ndayız
    at = _run(_run(at.button(key="room_go_2").click()))
    assert any("Mutfak" in m.value and "scene" in m.value for m in at.markdown)


def test_end_screen_counts_wasted_evidence(fresh_db):
    at = _start_game(_logged_in_app())
    sid = at.session_state.session_id
    collect_clue(sid, 5)
    collect_clue(sid, 6)
    at = _run(at.radio(key="game_tab").set_value("🗣️ Sorgu Odası"))
    at = _run(at.selectbox(key="clue_select_1").set_value(6))  # yanlış
    at = _run(_run(at.button(key="confront_btn_1").click()))
    at = _run(at.selectbox(key="clue_select_1").set_value(5))  # doğru
    at = _run(_run(at.button(key="confront_btn_1").click()))

    at = _run(at.radio(key="game_tab").set_value("⚖️ Suçlama"))
    at = _run(at.button(key="sec_1").click())
    at = _run(_run(_button(at, "Suçla").click()))
    stats = [m.value for m in at.markdown if "stat" in m.value and "BOŞA SUNULAN" in m.value]
    assert any('<div class="v">1</div>' in s for s in stats)
    assert any("RÜTBE · DEDEKTİF" in m.value for m in at.markdown)  # kazandı ama eksik: 1 yıldız


def test_hotspot_opens_clue_without_page_reload(fresh_db):
    """Büyüteç bir bağlantı değil düğme: tıklayınca adres değişmez, delil penceresi açılır."""
    at = _start_game(_logged_in_app())
    hotspots = [b for b in at.button if b.key and b.key.startswith("hs_p_")]
    assert hotspots, [b.key for b in at.button]
    clue_id = int(hotspots[0].key.removeprefix("hs_p_"))

    at = _run(hotspots[0].click())

    assert "clue_id" not in at.query_params
    assert "open_clue_id" not in at.session_state  # pencere ✕ ile kapanırsa yeniden açılmasın
    assert any(b.label == "💼 Çantaya Koy" for b in at.button)

    at = _run(_button(at, "💼 Çantaya Koy").click())
    with db.get_connection() as conn:
        assert conn.execute(
            "SELECT COUNT(*) FROM session_clues WHERE session_id = ? AND clue_id = ?",
            (at.session_state.session_id, clue_id),
        ).fetchone()[0] == 1
    assert any(b.key == f"hs_f_{clue_id}" for b in at.button)
