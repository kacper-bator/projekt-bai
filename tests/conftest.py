"""
conftest.py
-----------
Wspólna konfiguracja dla testów (pytest automatycznie wczytuje ten plik).

Najważniejsza rzecz: testy NIE działają na Twojej roboczej bazie app.db.
Fixture 'client' tworzy świeżą, tymczasową bazę danych dla każdego testu,
dzięki czemu testy są niezależne, powtarzalne i nie psują Twoich danych.
"""

import os
import sys
import pytest

# Dodajemy katalog główny projektu do ścieżki, aby dało się
# zaimportować app, database, validators z poziomu folderu tests/.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import database          # noqa: E402
from app import app as flask_app  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Zwraca klienta testowego Flask podłączonego do świeżej bazy testowej."""
    # 1) Przekieruj ścieżkę bazy na plik tymczasowy (osobny dla każdego testu).
    test_db = tmp_path / "test_app.db"
    monkeypatch.setattr(database, "DB_PATH", str(test_db))

    # 2) Zbuduj schemat + dane testowe w bazie tymczasowej.
    database.init_db()

    # 3) Wydaj klienta testowego.
    flask_app.config["TESTING"] = True
    with flask_app.test_client() as c:
        yield c
