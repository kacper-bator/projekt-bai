"""
validators.py
-------------
Warstwa walidacji i sanityzacji danych po stronie SERWERA.

To jest właściwa granica bezpieczeństwa aplikacji. Walidacja po stronie
klienta (w przeglądarce) służy wyłącznie wygodzie użytkownika i MOŻNA JĄ
OBEJŚĆ (np. wysyłając żądanie z pominięciem formularza). Dlatego każde dane
muszą zostać ponownie sprawdzone tutaj, zanim trafią do bazy lub na ekran.

Stosujemy dwie komplementarne techniki:
  1. WALIDACJA  – sprawdzenie, czy dane mają dozwolony format (whitelista).
                  Dane niespełniające reguł są ODRZUCANE.
  2. SANITYZACJA – oczyszczenie treści z potencjalnie groźnych elementów
                   (np. znaczników HTML/JS) PRZED przetworzeniem.
"""

import re
import bleach


# ------------------------------------------------------------------
#  WALIDACJA – podejście "whitelist" (dozwolone, a nie zakazane)
# ------------------------------------------------------------------
#
#  Filozofia: zamiast próbować wyliczyć wszystkie złe znaki (czarna lista,
#  którą łatwo obejść), definiujemy ZBIÓR DOZWOLONYCH znaków. Cokolwiek
#  spoza zbioru => odrzucamy. To znacznie bezpieczniejsze podejście.

# Login: litery, cyfry, podkreślenie i kropka, długość 3–30.
USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_.]{3,30}$")

# Hasło: dowolne widoczne znaki, długość 4–100 (tu pilnujemy głównie długości).
PASSWORD_MIN, PASSWORD_MAX = 4, 100

# Autor komentarza: litery (też polskie), spacja, długość 1–40.
AUTHOR_PATTERN = re.compile(r"^[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż \-]{1,40}$")

# Maksymalna długość treści komentarza.
CONTENT_MAX = 500


def validate_username(username: str):
    """Zwraca (True, None) gdy login poprawny, w przeciwnym razie (False, komunikat)."""
    if not USERNAME_PATTERN.match(username or ""):
        return False, (
            "Login może zawierać tylko litery, cyfry, kropkę i podkreślenie "
            "(3–30 znaków)."
        )
    return True, None


def validate_password(password: str):
    """Sprawdza długość hasła."""
    if not (PASSWORD_MIN <= len(password or "") <= PASSWORD_MAX):
        return False, f"Hasło musi mieć od {PASSWORD_MIN} do {PASSWORD_MAX} znaków."
    return True, None


def validate_author(author: str):
    """Waliduje pole autora komentarza."""
    if not AUTHOR_PATTERN.match(author or ""):
        return False, "Autor może zawierać tylko litery i spacje (1–40 znaków)."
    return True, None


def validate_content(content: str):
    """Waliduje długość treści komentarza (treść dodatkowo sanityzujemy niżej)."""
    if not content or not content.strip():
        return False, "Treść komentarza nie może być pusta."
    if len(content) > CONTENT_MAX:
        return False, f"Treść komentarza może mieć maksymalnie {CONTENT_MAX} znaków."
    return True, None


# ------------------------------------------------------------------
#  SANITYZACJA – oczyszczanie treści z HTML/JS
# ------------------------------------------------------------------
#
#  Dla komentarzy NIE chcemy pozwolić na ŻADNE znaczniki HTML. Bleach
#  usuwa (escapuje) wszystkie tagi, więc np. <script> stanie się nieszkodliwym
#  tekstem. To realizuje wymóg "filtrów sanityzujących oczyszczających ciągi
#  znaków przed ich przetworzeniem".

def sanitize_comment(content: str) -> str:
    """Usuwa wszelkie znaczniki HTML z treści komentarza.

    tags=[]   -> brak dozwolonych tagów,
    strip=True -> niedozwolone tagi są USUWANE z treści. Dzięki temu nie
                  powstają encje HTML (np. &lt;), które przy późniejszym
                  automatycznym escapowaniu Jinja2 dawałyby podwójne
                  kodowanie. Treść trafia do bazy jako czysty tekst, a
                  ostateczne kodowanie na wyjściu wykonuje już szablon.

    Przykład: "<script>alert('x')</script>" -> "alert('x')"
    (groźny znacznik zniknął, pozostał nieszkodliwy tekst).
    """
    return bleach.clean(content or "", tags=[], attributes={}, strip=True)


# ------------------------------------------------------------------
#  Szybki test modułu: python validators.py
# ------------------------------------------------------------------
if __name__ == "__main__":
    print("Walidacja loginu 'admin':", validate_username("admin"))
    print("Walidacja loginu \"admin' -- \":", validate_username("admin' -- "))
    print("Sanityzacja XSS:", sanitize_comment("<script>alert('x')</script>"))
