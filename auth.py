import os
import re
import ssl
import smtplib
import secrets
import bcrypt

from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from dotenv import load_dotenv

from database import get_connection

load_dotenv()


def _now():
    return datetime.now(timezone.utc)


def _parse_time(value):
    return datetime.fromisoformat(value)


def register_user(name, email, password):
    name = name.strip()
    email = email.lower().strip()

    if not name or not email or not password:
        return False, "Please fill all fields."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return False, "Please enter a valid email address."

    hashed_password = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO users(name, email, password)
            VALUES (?, ?, ?)
        """, (name, email, hashed_password))

        conn.commit()
        return True, "Registration successful!"

    except Exception as error:
        if "UNIQUE" in str(error).upper():
            return False, "Email already registered."

        return False, "Registration failed. Please try again."

    finally:
        conn.close()


def login_user(email, password):
    email = email.lower().strip()

    conn = get_connection()

    user = conn.execute("""
        SELECT id, name, email, password
        FROM users
        WHERE email=?
    """, (email,)).fetchone()

    conn.close()

    if user:
        stored_password = user[3].encode("utf-8")

        if bcrypt.checkpw(
            password.encode("utf-8"),
            stored_password
        ):
            return {
                "id": user[0],
                "name": user[1],
                "email": user[2]
            }

    return None


def _send_otp_email(email, otp):
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_APP_PASSWORD")
    sender_email = os.getenv("SMTP_FROM") or smtp_user

    if not smtp_user or not smtp_password or not sender_email:
        raise ValueError(
            "Email settings are missing. Configure SMTP in your .env file."
        )

    message = EmailMessage()
    message["Subject"] = "NutriGuard AI - Password Reset OTP"
    message["From"] = sender_email
    message["To"] = email

    message.set_content(f"""
Hello,

Your NutriGuard AI password reset OTP is:

{otp}

This OTP expires in 10 minutes.

If you did not request this password reset, please ignore this email.

Regards,
NutriGuard AI Team
""")

    context = ssl.create_default_context()

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls(context=context)
        server.login(smtp_user, smtp_password)
        server.send_message(message)


def create_password_reset(email):
    email = email.lower().strip()

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return False, "Please enter a valid email address."

    conn = get_connection()

    try:
        user = conn.execute("""
            SELECT id FROM users
            WHERE email=?
        """, (email,)).fetchone()

        # Do not disclose whether an account exists.
        if not user:
            return True, (
                "If this email is registered, an OTP will be sent."
            )

        user_id = user[0]

        previous = conn.execute("""
            SELECT created_at
            FROM password_resets
            WHERE user_id=?
        """, (user_id,)).fetchone()

        if previous:
            last_sent = _parse_time(previous[0])

            if _now() - last_sent < timedelta(seconds=60):
                return False, (
                    "Please wait 60 seconds before requesting another OTP."
                )

        otp = f"{secrets.randbelow(1000000):06d}"

        otp_hash = bcrypt.hashpw(
            otp.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        now = _now()
        expires = now + timedelta(minutes=10)

        # Save OTP only after successful email delivery.
        _send_otp_email(email, otp)

        conn.execute("""
            INSERT INTO password_resets
            (user_id, otp_hash, expires_at, created_at, attempts, verified_at)
            VALUES (?, ?, ?, ?, 0, NULL)
            ON CONFLICT(user_id) DO UPDATE SET
                otp_hash=excluded.otp_hash,
                expires_at=excluded.expires_at,
                created_at=excluded.created_at,
                attempts=0,
                verified_at=NULL
        """, (
            user_id,
            otp_hash,
            expires.isoformat(),
            now.isoformat()
        ))

        conn.commit()

        return True, "OTP sent to your registered email address."

    except Exception:
        conn.rollback()
        return False, (
            "Unable to send OTP. Check your email settings and try again."
        )

    finally:
        conn.close()


def verify_reset_otp(email, otp):
    email = email.lower().strip()
    otp = otp.strip()

    if not re.fullmatch(r"\d{6}", otp):
        return False, "Enter a valid 6-digit OTP."

    conn = get_connection()

    try:
        row = conn.execute("""
            SELECT pr.user_id, pr.otp_hash, pr.expires_at, pr.attempts
            FROM password_resets pr
            JOIN users u ON u.id = pr.user_id
            WHERE u.email=?
        """, (email,)).fetchone()

        if not row:
            return False, "Invalid or expired OTP."

        user_id, otp_hash, expires_at, attempts = row

        if attempts >= 5:
            return False, "Too many incorrect attempts. Request a new OTP."

        if _now() > _parse_time(expires_at):
            conn.execute("""
                DELETE FROM password_resets
                WHERE user_id=?
            """, (user_id,))

            conn.commit()
            return False, "OTP expired. Please request a new one."

        if not bcrypt.checkpw(
            otp.encode("utf-8"),
            otp_hash.encode("utf-8")
        ):
            conn.execute("""
                UPDATE password_resets
                SET attempts=attempts+1
                WHERE user_id=?
            """, (user_id,))

            conn.commit()
            return False, "Incorrect OTP. Please try again."

        conn.execute("""
            UPDATE password_resets
            SET verified_at=?
            WHERE user_id=?
        """, (_now().isoformat(), user_id))

        conn.commit()
        return True, "OTP verified successfully."

    finally:
        conn.close()


def reset_password(email, new_password):
    email = email.lower().strip()

    if len(new_password) < 8:
        return False, "Password must contain at least 8 characters."

    conn = get_connection()

    try:
        row = conn.execute("""
            SELECT pr.user_id, pr.expires_at, pr.verified_at
            FROM password_resets pr
            JOIN users u ON u.id = pr.user_id
            WHERE u.email=?
        """, (email,)).fetchone()

        if not row:
            return False, "Please verify your OTP first."

        user_id, expires_at, verified_at = row

        if not verified_at:
            return False, "Please verify your OTP first."

        if _now() > _parse_time(expires_at):
            conn.execute("""
                DELETE FROM password_resets
                WHERE user_id=?
            """, (user_id,))

            conn.commit()
            return False, "OTP expired. Please request a new one."

        hashed_password = bcrypt.hashpw(
            new_password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        conn.execute("""
            UPDATE users
            SET password=?
            WHERE id=?
        """, (hashed_password, user_id))

        conn.execute("""
            DELETE FROM password_resets
            WHERE user_id=?
        """, (user_id,))

        conn.commit()

        return True, "Password changed successfully. Please sign in."

    except Exception:
        conn.rollback()
        return False, "Password reset failed. Please try again."

    finally:
        conn.close()