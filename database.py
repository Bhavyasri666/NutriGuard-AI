import sqlite3

DB_NAME = "nutriguard.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS health_profiles (
            user_id INTEGER PRIMARY KEY,
            conditions TEXT,
            allergies TEXT,
            preferences TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS scan_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            food_name TEXT,
            ingredients TEXT,
            result TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS password_resets (
            user_id INTEGER PRIMARY KEY,
            otp_hash TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            created_at TEXT NOT NULL,
            attempts INTEGER DEFAULT 0,
            verified_at TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


def save_scan(user_id, food_name, ingredients, result):
    conn = get_connection()

    conn.execute("""
        INSERT INTO scan_history
        (user_id, food_name, ingredients, result)
        VALUES (?, ?, ?, ?)
    """, (user_id, food_name, ingredients, result))

    conn.commit()
    conn.close()


def get_history(user_id):
    conn = get_connection()

    data = conn.execute("""
        SELECT id, food_name, ingredients, result, created_at
        FROM scan_history
        WHERE user_id=?
        ORDER BY id DESC
    """, (user_id,)).fetchall()

    conn.close()
    return data


def delete_scan(scan_id, user_id):
    conn = get_connection()

    conn.execute("""
        DELETE FROM scan_history
        WHERE id=? AND user_id=?
    """, (scan_id, user_id))

    conn.commit()
    conn.close()


def clear_history(user_id):
    conn = get_connection()

    conn.execute("""
        DELETE FROM scan_history
        WHERE user_id=?
    """, (user_id,))

    conn.commit()
    conn.close()


def save_health_profile(user_id, conditions, allergies, preferences):
    conn = get_connection()

    conn.execute("""
        INSERT INTO health_profiles
        (user_id, conditions, allergies, preferences)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            conditions=excluded.conditions,
            allergies=excluded.allergies,
            preferences=excluded.preferences
    """, (user_id, conditions, allergies, preferences))

    conn.commit()
    conn.close()


def get_health_profile(user_id):
    conn = get_connection()

    data = conn.execute("""
        SELECT conditions, allergies, preferences
        FROM health_profiles
        WHERE user_id=?
    """, (user_id,)).fetchone()

    conn.close()
    return data