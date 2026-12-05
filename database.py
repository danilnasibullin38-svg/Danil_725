import sqlite3
import random
from datetime import datetime, timedelta

DB_NAME = "trash_bin.db"

def create_tables():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS measurements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            fill_level INTEGER,
            status TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            event_type TEXT,
            description TEXT,
            fill_level INTEGER,
            measurement_id INTEGER,
            FOREIGN KEY (measurement_id) REFERENCES measurements (id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY,
            almost_full_threshold INTEGER,
            full_threshold INTEGER
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM settings")
    if cursor.fetchone()[0] == 0:

        cursor.execute("INSERT INTO settings VALUES (1, 50, 90)")
    conn.commit()
    conn.close()

def get_status(level, almost, full):

    if level < almost:
        return "Свободен"
    elif level < full:
        return "Почти заполнен"
    else:
        return "Заполнен"

def fill_random(count=20):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    now = datetime.now()
    almost, full = get_settings()
    level = 0
    for i in range(count):
        level = min(level + random.randint(3, 9), 100)
        status = get_status(level, almost, full)
        time_str = (now - timedelta(minutes=i*5)).strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("INSERT INTO measurements (timestamp, fill_level, status) VALUES (?, ?, ?)",
                       (time_str, level, status))
        mid = cursor.lastrowid

        cursor.execute("INSERT INTO events (timestamp, event_type, description, fill_level, measurement_id) VALUES (?, ?, ?, ?, ?)",
                       (time_str, "Пополнение", f"Уровень вырос до {level}%", level, mid))
    conn.commit()
    conn.close()

def get_last(limit=10):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT timestamp, fill_level, status FROM measurements ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_all_events():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT timestamp, event_type, description, fill_level FROM events ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_settings():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT almost_full_threshold, full_threshold FROM settings WHERE id = 1")
    row = cursor.fetchone()
    conn.close()
    return row

def save_settings(almost, full):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE settings SET almost_full_threshold = ?, full_threshold = ? WHERE id = 1",
                   (almost, full))
    conn.commit()
    conn.close()

def add_measurement(level, status):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    time_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO measurements (timestamp, fill_level, status) VALUES (?, ?, ?)",
                   (time_str, level, status))
    mid = cursor.lastrowid
    conn.commit()
    conn.close()
    return mid

def add_event(event_type, description, fill_level=None, measurement_id=None):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    time_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO events (timestamp, event_type, description, fill_level, measurement_id) VALUES (?, ?, ?, ?, ?)",
                   (time_str, event_type, description, fill_level, measurement_id))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_tables()
    fill_random(20)
    print("Последние измерения:")
    for row in get_last(5):
        print(row)
    print("Настройки:", get_settings())