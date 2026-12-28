
import sqlite3
from datetime import datetime

DATABASE_NAME = "life_link.db"


def get_connection():
    return sqlite3.connect(DATABASE_NAME)


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id TEXT UNIQUE NOT NULL,
            location TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            severity TEXT NOT NULL,
            description TEXT,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def save_incident(incident_id, location, latitude, longitude,
                  severity, description, status):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO incidents (
                incident_id, location, latitude, longitude,
                severity, description, status, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            incident_id,
            location,
            latitude,
            longitude,
            severity,
            description,
            status,
            datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        ))

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


def get_incidents():
    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT incident_id, location, severity,
               status, created_at
        FROM incidents
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    connection.close()

    return records
