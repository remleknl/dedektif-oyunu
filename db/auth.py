from __future__ import annotations

import hashlib
import hmac
import os
import re
import secrets
import smtplib
import sqlite3
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage


def _utc_now() -> datetime:
    """DeprecationWarning üretmeden UTC zamanını döndürür."""
    return datetime.now(timezone.utc)


def _hash_password(password: str, salt_hex: str | None = None) -> str:
    salt = bytes.fromhex(salt_hex) if salt_hex else os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"{salt.hex()}${digest.hex()}"


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt_hex, digest_hex = stored_hash.split("$", 1)
    except ValueError:
        return False
    computed = _hash_password(password, salt_hex).split("$", 1)[1]
    return hmac.compare_digest(computed, digest_hex)


def validate_password(password: str) -> tuple[bool, str]:
    """Güçlü şifre kurallarını kontrol eder."""
    if len(password) < 8:
        return False, "Şifre en az 8 karakter olmalıdır."
    if not re.search(r"[A-Z]", password):
        return False, "Şifre en az 1 büyük harf içermelidir."
    if not re.search(r"[a-z]", password):
        return False, "Şifre en az 1 küçük harf içermelidir."
    if not re.search(r"\d", password):
        return False, "Şifre en az 1 rakam içermelidir."
    return True, ""


def _send_reset_email(to_email: str, code: str, ttl_minutes: int) -> tuple[bool, str]:
    """SMTP ortam değişkenleri tanımlıysa 6 haneli doğrulama kodunu e-postayla gönderir."""
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASS")
    mail_from = os.getenv("SMTP_FROM", smtp_user or "")

    if not smtp_user or not smtp_pass:
        return False, "E-posta sunucusu (SMTP_USER / SMTP_PASS) yapılandırılmamış."

    msg = EmailMessage()
    msg["Subject"] = "Dedektif Oyunu - Şifre Sıfırlama Kodu"
    msg["From"] = mail_from
    msg["To"] = to_email
    msg.set_content(
        f"Merhaba,\n\n"
        f"Şifreni sıfırlamak için 6 haneli doğrulama kodun: {code}\n\n"
        f"Bu kod {ttl_minutes} dakika boyunca geçerlidir ve tek kullanımlıktır.\n"
        f"Eğer bu talebi sen yapmadıysan bu e-postayı görmezden gelebilirsin."
    )

    try:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        return True, "Doğrulama kodu e-posta adresine gönderildi (10 dakika geçerli)."
    except Exception as exc:
        return False, f"E-posta gönderilemedi: {exc}"


def register_user(conn: sqlite3.Connection, username: str, email: str, password: str) -> tuple[bool, str]:
    clean_username = username.strip()
    clean_email = email.strip().lower()

    if len(clean_username) < 3:
        return False, "Kullanıcı adı en az 3 karakter olmalıdır."
    if "@" not in clean_email or "." not in clean_email.split("@")[-1]:
        return False, "Lütfen geçerli bir e-posta adresi girin."

    ok_pw, pw_msg = validate_password(password)
    if not ok_pw:
        return False, pw_msg

    try:
        conn.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (clean_username, clean_email, _hash_password(password)),
        )
        conn.commit()
        return True, "Profil başarıyla oluşturuldu. Şimdi giriş yapabilirsin."
    except sqlite3.IntegrityError as exc:
        msg = str(exc).lower()
        if "username" in msg:
            return False, "Bu kullanıcı adı zaten alınmış."
        if "email" in msg:
            return False, "Bu e-posta adresi zaten kayıtlı."
        return False, "Kayıt sırasında bir çakışma oluştu."


def login_user(conn: sqlite3.Connection, identifier: str, password: str) -> tuple[dict | None, str]:
    clean_id = identifier.strip()
    row = conn.execute(
        """
        SELECT id, username, email, password_hash
        FROM users
        WHERE lower(email) = lower(?) OR lower(username) = lower(?)
        """,
        (clean_id, clean_id),
    ).fetchone()

    if not row or not _verify_password(password, row["password_hash"]):
        return None, "Kullanıcı adı/e-posta veya şifre hatalı."

    return (
        {"id": row["id"], "username": row["username"], "email": row["email"]},
        "Giriş başarılı.",
    )


def create_reset_code(
    conn: sqlite3.Connection, email: str, ttl_minutes: int = 10
) -> tuple[str | None, str]:
    clean_email = email.strip().lower()
    user = conn.execute(
        "SELECT id FROM users WHERE lower(email) = ?",
        (clean_email,),
    ).fetchone()

    if not user:
        return None, "Bu e-posta adresiyle kayıtlı bir profil bulunamadı."

    code = f"{secrets.randbelow(1_000_000):06d}"
    expires_at = (_utc_now() + timedelta(minutes=ttl_minutes)).strftime("%Y-%m-%d %H:%M:%S")

    conn.execute(
        "UPDATE password_reset_codes SET used = 1 WHERE user_id = ? AND used = 0",
        (user["id"],),
    )
    conn.execute(
        "INSERT INTO password_reset_codes (user_id, code, expires_at, used) VALUES (?, ?, ?, 0)",
        (user["id"], code, expires_at),
    )
    conn.commit()

    sent, mail_msg = _send_reset_email(clean_email, code, ttl_minutes)
    if sent:
        return code, mail_msg
    return code, f"Doğrulama kodu oluşturuldu ancak e-posta gönderilemedi: {mail_msg}"


def reset_password_with_code(
    conn: sqlite3.Connection, email: str, code: str, new_password: str
) -> tuple[bool, str]:
    ok_pw, pw_msg = validate_password(new_password)
    if not ok_pw:
        return False, pw_msg

    clean_email = email.strip().lower()
    clean_code = code.strip()
    now_str = _utc_now().strftime("%Y-%m-%d %H:%M:%S")

    row = conn.execute(
        """
        SELECT prc.id AS code_id, prc.user_id, prc.expires_at, prc.used
        FROM password_reset_codes prc
        JOIN users u ON u.id = prc.user_id
        WHERE lower(u.email) = ? AND prc.code = ?
        ORDER BY prc.id DESC
        LIMIT 1
        """,
        (clean_email, clean_code),
    ).fetchone()

    if not row:
        return False, "Doğrulama kodu hatalı."
    if row["used"]:
        return False, "Bu kod daha önce kullanılmış."
    if row["expires_at"] < now_str:
        return False, "Doğrulama kodunun süresi dolmuş. Yeni kod isteyin."

    conn.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (_hash_password(new_password), row["user_id"]),
    )
    conn.execute(
        "UPDATE password_reset_codes SET used = 1 WHERE id = ?",
        (row["code_id"],),
    )
    conn.commit()
    return True, "Şifren güncellendi. Yeni şifrenle giriş yapabilirsin."


def get_or_create_user_session(
    conn: sqlite3.Connection, user_id: int, player_name: str, scenario_key: str
) -> tuple[int, bool]:
    """Kullanıcının o senaryoda aktif oturumu varsa kaldığı yerden döndürür, yoksa yeni oturum açar.
    Dönüş: (session_id, resumed_bool)
    """
    existing = conn.execute(
        """
        SELECT id
        FROM game_sessions
        WHERE user_id = ? AND scenario_key = ? AND status = 'active'
        ORDER BY id DESC
        LIMIT 1
        """,
        (user_id, scenario_key),
    ).fetchone()

    if existing:
        return int(existing["id"]), True

    cursor = conn.execute(
        """
        INSERT INTO game_sessions (scenario_key, player_name, user_id, status)
        VALUES (?, ?, ?, 'active')
        """,
        (scenario_key, player_name, user_id),
    )
    conn.commit()
    return int(cursor.lastrowid), False


def restart_user_session(
    conn: sqlite3.Connection, user_id: int, player_name: str, scenario_key: str
) -> int:
    """Kullanıcının o senaryodaki aktif oturumunu kapatıp sıfırdan yeni oturum başlatır."""
    conn.execute(
        """
        UPDATE game_sessions
        SET status = 'lost', completed_at = datetime('now')
        WHERE user_id = ? AND scenario_key = ? AND status = 'active'
        """,
        (user_id, scenario_key),
    )
    cursor = conn.execute(
        """
        INSERT INTO game_sessions (scenario_key, player_name, user_id, status)
        VALUES (?, ?, ?, 'active')
        """,
        (scenario_key, player_name, user_id),
    )
    conn.commit()
    return int(cursor.lastrowid)


# ── Giriş jetonları ───────────────────────────────────────────────────────────
_LOGIN_TOKENS: dict[str, int] = {}


def issue_login_token(user_id: int) -> str:
    token = secrets.token_urlsafe(24)
    _LOGIN_TOKENS[token] = int(user_id)
    return token


def resolve_login_token(conn: sqlite3.Connection, token: str | None) -> dict | None:
    if not token:
        return None
    user_id = _LOGIN_TOKENS.get(token)
    if user_id is None:
        return None
    row = conn.execute(
        "SELECT id, username, email FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    if not row:
        return None
    return {"id": row["id"], "username": row["username"], "email": row["email"]}


def revoke_login_token(token: str | None) -> None:
    if token:
        _LOGIN_TOKENS.pop(token, None)


def has_active_session(conn: sqlite3.Connection, user_id: int, scenario_key: str) -> bool:
    """Kullanıcının bu senaryoda devam edebileceği aktif bir oturumu var mı?"""
    row = conn.execute(
        """
        SELECT 1 FROM game_sessions
        WHERE user_id = ? AND scenario_key = ? AND status = 'active'
        LIMIT 1
        """,
        (user_id, scenario_key),
    ).fetchone()
    return row is not None