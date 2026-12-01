import sqlite3

DB_NAME = "bookings.db"  # файл базы появится в папке бота


def init_db():
    # Создаём таблицу, если её ещё нет. Таблица — как лист Excel со столбцами
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service TEXT NOT NULL,
                day TEXT NOT NULL,
                hour INTEGER NOT NULL,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                user_id INTEGER NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def add_booking(service, day, hour, name, phone, user_id):
    # Добавляем одну строку (запись клиента)
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "INSERT INTO bookings (service, day, hour, name, phone, user_id) VALUES (?, ?, ?, ?, ?, ?)",
            (service, day, hour, name, phone, user_id),
        )


def get_busy_hours(day):
    # Возвращаем список занятых часов на день, например [12, 16]
    with sqlite3.connect(DB_NAME) as conn:
        rows = conn.execute(
            "SELECT hour FROM bookings WHERE day = ?", (day,)
        ).fetchall()
    return [row[0] for row in rows]
