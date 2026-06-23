"""
database.py
-----------
Obsługa połączenia z bazą SQLite oraz jej inicjalizacja.
"""

import sqlite3
import os

# Ścieżka do pliku bazy danych (powstanie obok tego pliku .py)
DB_PATH = os.path.join(os.path.dirname(__file__), "app.db")


def get_connection():
    """Zwraca nowe połączenie z bazą.

    row_factory = sqlite3.Row sprawia, że wyniki zapytań można
    odczytywać jak słowniki, np. row["username"].
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Tworzy bazę od nowa na podstawie schema.sql i wgrywa dane testowe."""
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    conn = get_connection()
    conn.executescript(schema_sql)
    conn.commit()
    conn.close()
    print("Baza danych została zainicjalizowana:", DB_PATH)


# Pozwala uruchomić: python database.py  -> odtworzy bazę
if __name__ == "__main__":
    init_db()
