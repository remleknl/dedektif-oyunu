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
        auth.register_user(conn, "dedektif1", "d1@ornek.com", "sifre123")
    at = _run(AppTest.from_file(APP))
    at.text_input[0].input("dedektif1")
    at.text_input[1].input("sifre123")
    return _run(_button(at, "Giriş Yap").click())


def test_register_from_ui(fresh_db):
    at = _run(AppTest.from_file(APP))
    at.text_input[2].input("yeni_dedektif")
    at.text_input[3].input("yeni@ornek.com")
    at.text_input[4].input("sifre123")
    at.text_input[5].input("sifre123")
    at = _run(_button(at, "Profil Oluştur").click())
    assert any("başarıyla" in s.value for s in at.success)


def test_full_game_win(fresh_db):
    at = _logged_in_app()
    assert at.session_state.current_user["username"] == "dedektif1"
    assert _button(at, "Kaldığın Yerden Devam Et").disabled

    at = _run(_button(at, "Oyunu Başlat").click())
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
    assert any("TEBRİKLER" in s.value for s in at.success)
    assert any("Gerçek katil: **Banu Tekin**" in m.value for m in at.markdown)

    at = _run(_button(at, "🔄 Yeniden Oyna").click())
    assert at.session_state.page == "home"


def test_wrong_accusation_loses(fresh_db):
    at = _logged_in_app()
    at = _run(_button(at, "Oyunu Başlat").click())
    at = _run(at.radio(key="game_tab").set_value("⚖️ Suçlama"))
    at = _run(at.button(key="sec_2").click())  # Aylin Karaca
    at = _run(_button(at, "Suçla").click())
    assert any("YANLIŞ SUÇLAMA" in e.value for e in at.error)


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
