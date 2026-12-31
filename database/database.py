
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "smart_home.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_table():

    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sensor_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                temperature REAL,
                motion INTEGER,
                light REAL,
                sound REAL,
                timestamp TEXT
            )
        """)


def save_reading(data):

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO sensor_readings
            (temperature, motion, light, sound, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (
            data["temperature"],
            data["motion"],
            data["light"],
            data["sound"],
            data["timestamp"]
        ))


def get_readings(limit=100):

    with get_connection() as conn:
        cursor = conn.execute("""
            SELECT temperature, motion, light, sound, timestamp
            FROM sensor_readings
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))

        rows = cursor.fetchall()

    return rows


if __name__ == "__main__":
    create_table()
    print("Smart Home database initialized successfully!")
