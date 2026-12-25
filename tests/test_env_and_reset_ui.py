""".env yükleme ve iki adımlı şifre sıfırlama ekranı."""
import os

from streamlit.testing.v1 import AppTest

from db import auth, db
from db.env import load_env_file

from .test_app_flow import APP, _button, _run


def test_load_env_file_reads_values(tmp_path, monkeypatch):
    for key in ("DEDEKTIF_A", "DEDEKTIF_B", "DEDEKTIF_C", "DEDEKTIF_D"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("DEDEKTIF_D", "terminalden")
    env_file = tmp_path / ".env"
    env_file.write_text(
        "# yorum\n\nDEDEKTIF_A=bir\nDEDEKTIF_B = \"iki = 2\"\nexport DEDEKTIF_C='üç'\n"
        "DEDEKTIF_D=dosyadan\ngecersiz satir\n",
        encoding="utf-8",
    )

    load_env_file(env_file)

    assert os.environ["DEDEKTIF_A"] == "bir"
    assert os.environ["DEDEKTIF_B"] == "iki = 2"
    assert os.environ["DEDEKTIF_C"] == "üç"
    assert os.environ["DEDEKTIF_D"] == "terminalden"  # terminaldeki değer korunur


def test_load_env_file_missing_file_is_ignored(tmp_path):
    load_env_file(tmp_path / "yok.env")


def _reset_tab_app(monkeypatch):
    sent = []
    monkeypatch.setattr(auth, "_send_reset_email", lambda to, code, ttl: (sent.append((to, code)) or (True, "ok")))
    with db.get_connection() as conn:
        auth.register_user(conn, "dedektif1", "d1@ornek.com", "Sifre123")
    return _run(AppTest.from_file(APP)), sent


def test_reset_asks_email_once(fresh_db, monkeypatch):
    at, sent = _reset_tab_app(monkeypatch)
    at.text_input(key="reset_email_input").input("d1@ornek.com")
    at = _run(_button(at, "6 Haneli Doğrulama Kodu Gönder").click())

    assert sent
    assert sent[0][0] == "d1@ornek.com"
    assert not at.error
    assert any("d1@ornek.com" in i.value for i in at.info)
    reset_keys = {t.key for t in at.text_input if t.key and t.key.startswith("reset_")}
    assert reset_keys == {"reset_code_input", "reset_new_pw", "reset_new_pw_2"}  # e-posta yeniden sorulmuyor

    at.text_input(key="reset_code_input").input(sent[0][1])
    at.text_input(key="reset_new_pw").input("YeniSifre123")
    at.text_input(key="reset_new_pw_2").input("YeniSifre123")
    at = _run(_button(at, "Şifreyi Güncelle").click())

    assert any("Giriş Yap" in s.value for s in at.success)
    with db.get_connection() as conn:
        assert auth.login_user(conn, "dedektif1", "YeniSifre123")[0]


def test_reset_wrong_code_keeps_step_two(fresh_db, monkeypatch):
    at, _ = _reset_tab_app(monkeypatch)
    at.text_input(key="reset_email_input").input("d1@ornek.com")
    at = _run(_button(at, "6 Haneli Doğrulama Kodu Gönder").click())

    at.text_input(key="reset_code_input").input("000000")
    at.text_input(key="reset_new_pw").input("YeniSifre123")
    at.text_input(key="reset_new_pw_2").input("YeniSifre123")
    at = _run(_button(at, "Şifreyi Güncelle").click())

    assert at.error
    assert at.session_state.reset_email == "d1@ornek.com"  # e-postayı yeniden yazmak gerekmez


def test_reset_without_smtp_shows_error(fresh_db, monkeypatch):
    for key in ("SMTP_USER", "SMTP_PASS"):
        monkeypatch.delenv(key, raising=False)
    with db.get_connection() as conn:
        auth.register_user(conn, "dedektif1", "d1@ornek.com", "Sifre123")
    at = _run(AppTest.from_file(APP))
    at.text_input(key="reset_email_input").input("d1@ornek.com")
    at = _run(_button(at, "6 Haneli Doğrulama Kodu Gönder").click())

    assert any("gönderilemedi" in e.value for e in at.error)
    assert "reset_email" not in at.session_state


def test_reset_demo_mode_shows_code_without_smtp(fresh_db, monkeypatch):
    for key in ("SMTP_USER", "SMTP_PASS"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("ALLOW_DEBUG_RESET_CODE", "1")
    with db.get_connection() as conn:
        auth.register_user(conn, "dedektif1", "d1@ornek.com", "Sifre123")
    at = _run(AppTest.from_file(APP))
    at.text_input(key="reset_email_input").input("d1@ornek.com")
    at = _run(_button(at, "6 Haneli Doğrulama Kodu Gönder").click())

    code = at.session_state.reset_debug_code
    assert code
    assert any(code in w.value for w in at.warning)
    at.text_input(key="reset_code_input").input(code)
    at.text_input(key="reset_new_pw").input("YeniSifre123")
    at.text_input(key="reset_new_pw_2").input("YeniSifre123")
    at = _run(_button(at, "Şifreyi Güncelle").click())
    with db.get_connection() as conn:
        assert auth.login_user(conn, "dedektif1", "YeniSifre123")[0]
