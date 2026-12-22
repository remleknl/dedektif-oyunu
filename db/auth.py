from __future__ import annotations

import hashlib
import hmac
import logging
import os
import re
import secrets
import smtplib
import sqlite3
import ssl
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

logger = logging.getLogger(__name__)

_PBKDF2_ITERATIONS = 600_000
_LEGACY_PBKDF2_ITERATIONS = 100_000
_MAX_RESET_ATTEMPTS = 5
_TOKEN_TTL = timedelta(hours=24)

# E-posta -> yanlış şifre sıfırlama kodu deneme sayısı
_RESET_ATTEMPTS: dict[str, int] = {}
# Token -> (user_id, expires_at_utc)
_LOGIN_TOKENS: dict[str, tuple[int, datetime]] = {}


def _utc_now() -> datetime:
    """DeprecationWarning üretmeden UTC zamanını döndürür."""
    return datetime.now(timezone.utc)


def _safe_log_id(value: str) -> str:
    """Log Injection'ı önler ve e-posta/kimlik değerini maskeler."""
    cleaned = str(value).replace("\r", "").replace("\n", "").strip()
    if "@" in cleaned:
        local, domain = cleaned.split("@", 1)
        masked_local = f"{local[:2]}***" if len(local) > 2 else "***"
        return f"{masked_local}@{domain}"
    return f"{cleaned[:2]}***" if len(cleaned) > 2 else "***"


def _hash_password(
    password: str,
    salt_hex: str | None = None,
    iterations: int = _PBKDF2_ITERATIONS,
) -> str:
    salt = bytes.fromhex(salt_hex) if salt_hex else os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"{salt.hex()}${digest.hex()}"


_DUMMY_HASH = _hash_password("timing-attack-mitigation-dummy", "00" * 16, _PBKDF2_ITERATIONS)


def _verify_password_with_rehash(password: str, stored_hash: str) -> tuple[bool, bool]:
    """Dönüş: (dogru_mu, yeniden_hash_gerekli_mi)."""
    try:
        salt_hex, digest_hex = stored_hash.split("$", 1)
    except ValueError:
        return False, False

    # Yeni 600.000 turlu hash ile kontrol
    computed = _hash_password(password, salt_hex, _PBKDF2_ITERATIONS).split("$", 1)[1]
    if hmac.compare_digest(computed, digest_hex):
        return True, False

    # Eski 100.000 turlu hesaplarla geriye dönük uyumluluk
    legacy_computed = _hash_password(password, salt_hex, _LEGACY_PBKDF2_ITERATIONS).split("$", 1)[1]
    if hmac.compare_digest(legacy_computed, digest_hex):
        return True, True

    return False, False


def _verify_password(password: str, stored_hash: str) -> bool:
    ok, _ = _verify_password_with_rehash(password, stored_hash)
    return ok


def _hash_reset_code(code: str) -> str:
    """6 haneli sıfırlama kodunu veritabanında düz metin saklamamak için hash'ler."""
    return hashlib.sha256(code.strip().encode("utf-8")).hexdigest()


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
        logger.warning("SMTP yapılandırması eksik (SMTP_USER / SMTP_PASS).")
        return False, "E-posta sunucusu şu anda yapılandırılmamış."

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
        context = ssl.create_default_context()
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
            server.starttls(context=context)
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        return True, "Doğrulama kodu e-posta adresine gönderildi (10 dakika geçerli)."
    except Exception:
        logger.exception("SMTP e-posta gönderimi başarısız oldu: %s", _safe_log_id(to_email))
        return False, "E-posta gönderilirken bir hata oluştu. Lütfen daha sonra tekrar deneyin."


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
        logger.info("Yeni kullanıcı kaydedildi: %s", _safe_log_id(clean_username))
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

    if not row:
        # Zamanlama saldırısıyla kullanıcı var/yok tespitini engellemek için sahte doğrulama
        _verify_password(password, _DUMMY_HASH)
        logger.warning("Başarısız giriş denemesi: %s", _safe_log_id(clean_id))
        return None, "Kullanıcı adı/e-posta veya şifre hatalı."

    ok, needs_rehash = _verify_password_with_rehash(password, row["password_hash"])
    if not ok:
        logger.warning("Başarısız giriş denemesi: %s", _safe_log_id(clean_id))
        return None, "Kullanıcı adı/e-posta veya şifre hatalı."

    if needs_rehash:
        conn.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (_hash_password(password), row["id"]),
        )
        conn.commit()
        logger.info("Eski şifre hash'i 600.000 tura yükseltildi (user_id=%s).", row["id"])

    return (
        {"id": row["id"], "username": row["username"], "email": row["email"]},
        "Giriş başarılı.",
    )


# Kod gönderildiğinde (ya da e-posta kayıtlı değilse) dönen ortak mesaj; kayıtlı
# e-postaların dışarıdan anlaşılmaması için iki durumda da aynıdır.
RESET_CODE_SENT_MSG = "Eğer bu e-posta adresi sistemde kayıtlıysa sıfırlama kodu gönderilmiştir."


def create_reset_code(
    conn: sqlite3.Connection, email: str, ttl_minutes: int = 10
) -> tuple[str | None, str]:
    clean_email = email.strip().lower()
    generic_msg = RESET_CODE_SENT_MSG

    user = conn.execute(
        "SELECT id FROM users WHERE lower(email) = ?",
        (clean_email,),
    ).fetchone()

    if not user:
        logger.info("Kayıtsız e-posta için sıfırlama talebi: %s", _safe_log_id(clean_email))
        return None, generic_msg

    code = f"{secrets.randbelow(1_000_000):06d}"
    code_hash = _hash_reset_code(code)
    expires_at = (_utc_now() + timedelta(minutes=ttl_minutes)).strftime("%Y-%m-%d %H:%M:%S")

    conn.execute(
        "UPDATE password_reset_codes SET used = 1 WHERE user_id = ? AND used = 0",
        (user["id"],),
    )
    conn.execute(
        "INSERT INTO password_reset_codes (user_id, code, expires_at, used) VALUES (?, ?, ?, 0)",
        (user["id"], code_hash, expires_at),
    )
    conn.commit()
    _RESET_ATTEMPTS.pop(clean_email, None)

    sent, mail_msg = _send_reset_email(clean_email, code, ttl_minutes)
    logger.info("Şifre sıfırlama kodu oluşturuldu (user_id=%s, mail_sent=%s).", user["id"], sent)
    expose_debug = os.getenv("ALLOW_DEBUG_RESET_CODE", "").lower() in {"1", "true", "yes"}
    returned_code = code if expose_debug else None

    if sent:
        return returned_code, generic_msg
    return returned_code, f"Doğrulama kodu oluşturuldu ancak e-posta gönderilemedi: {mail_msg}"


def reset_password_with_code(
    conn: sqlite3.Connection, email: str, code: str, new_password: str
) -> tuple[bool, str]:
    ok_pw, pw_msg = validate_password(new_password)
    if not ok_pw:
        return False, pw_msg

    clean_email = email.strip().lower()
    clean_code = code.strip()
    now_str = _utc_now().strftime("%Y-%m-%d %H:%M:%S")

    attempts = _RESET_ATTEMPTS.get(clean_email, 0)
    if attempts >= _MAX_RESET_ATTEMPTS:
        return False, "Çok fazla hatalı deneme yaptınız. Lütfen yeni bir doğrulama kodu isteyin."

    row = conn.execute(
        """
        SELECT prc.id AS code_id, prc.user_id, prc.code, prc.expires_at, prc.used
        FROM password_reset_codes prc
        JOIN users u ON u.id = prc.user_id
        WHERE lower(u.email) = ?
        ORDER BY prc.id DESC
        LIMIT 1
        """,
        (clean_email,),
    ).fetchone()

    if not row or row["used"]:
        return False, "Doğrulama kodu hatalı veya daha önce kullanılmış."

    if row["expires_at"] < now_str:
        return False, "Doğrulama kodunun süresi dolmuş. Yeni kod isteyin."

    expected_hash = _hash_reset_code(clean_code)
    if not hmac.compare_digest(row["code"], expected_hash):
        attempts += 1
        _RESET_ATTEMPTS[clean_email] = attempts
        logger.warning(
            "Hatalı şifre sıfırlama kodu denemesi (%s/%s): %s",
            attempts,
            _MAX_RESET_ATTEMPTS,
            _safe_log_id(clean_email),
        )

        if attempts >= _MAX_RESET_ATTEMPTS:
            conn.execute(
                "UPDATE password_reset_codes SET used = 1 WHERE id = ?",
                (row["code_id"],),
            )
            conn.commit()
            return False, "Çok fazla hatalı deneme yaptınız. Kod iptal edildi, yeni kod isteyin."

        return False, "Doğrulama kodu hatalı."

    conn.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (_hash_password(new_password), row["user_id"]),
    )
    conn.execute(
        "UPDATE password_reset_codes SET used = 1 WHERE id = ?",
        (row["code_id"],),
    )
    conn.commit()

    _RESET_ATTEMPTS.pop(clean_email, None)
    revoke_user_tokens(row["user_id"])
    logger.info("Kullanıcı şifresi sıfırlandı ve aktif jetonlar iptal edildi (user_id=%s).", row["user_id"])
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
def issue_login_token(user_id: int) -> str:
    token = secrets.token_urlsafe(24)
    _LOGIN_TOKENS[token] = (int(user_id), _utc_now() + _TOKEN_TTL)
    return token


def resolve_login_token(conn: sqlite3.Connection, token: str | None) -> dict | None:
    if not token:
        return None
    entry = _LOGIN_TOKENS.get(token)
    if entry is None:
        return None

    user_id, expires_at = entry
    if _utc_now() >= expires_at:
        _LOGIN_TOKENS.pop(token, None)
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


def revoke_user_tokens(user_id: int) -> None:
    """Verilen kullanıcıya ait tüm aktif giriş jetonlarını iptal eder."""
    expired_or_user = [t for t, (uid, _) in _LOGIN_TOKENS.items() if uid == user_id]
    for t in expired_or_user:
        _LOGIN_TOKENS.pop(t, None)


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
