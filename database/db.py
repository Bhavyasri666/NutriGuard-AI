
import sqlite3
import json
from pathlib import Path
from datetime import datetime


# Database path
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "nutriguard.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


# Create database tables
def init_db():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS food_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT,
            brand TEXT,
            ingredients TEXT,
            nutrition_facts TEXT,
            marketing_claims TEXT,
            serving_size TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


# Save food analysis
def save_analysis(data):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO food_analysis (
            product_name,
            brand,
            ingredients,
            nutrition_facts,
            marketing_claims,
            serving_size,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        data.get("product_name"),
        data.get("brand"),
        json.dumps(data.get("ingredients", [])),
        json.dumps(data.get("nutrition_facts", {})),
        json.dumps(data.get("marketing_claims", [])),
        data.get("serving_size"),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


# Retrieve analysis history
def get_history():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM food_analysis
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return records


# Delete analysis history
def delete_analysis(record_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM food_analysis WHERE id = ?",
        (record_id,)
    )

    conn.commit()
    conn.close()
