# Projekt: Bezpieczeństwo aplikacji internetowych

Analiza podatności **SQL Injection** i **XSS** oraz zaprojektowanie
dwuwarstwowej (klient + serwer) weryfikacji danych. Aplikacja istnieje
w dwóch wariantach: **podatnym** (do demonstracji ataków) oraz
**zabezpieczonym** (do wykazania skuteczności obrony), co pozwala
porównać oba podejścia w testach penetracyjnych.

> ⚠️ Wersja podatna zawiera celowe luki. Uruchamiaj wyłącznie lokalnie,
> na własnej maszynie, do celów edukacyjnych.

## Stack technologiczny
- Python 3 + Flask (backend)
- SQLite (baza danych)
- HTML/CSS + odrobina JavaScript (frontend)

## Uruchomienie

```bash
# 1. (zalecane) wirtualne środowisko
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. zależności
pip install -r requirements.txt

# 3. inicjalizacja bazy danych
python database.py

# 4. start aplikacji
python app.py
```

Aplikacja dostępna pod adresem: http://127.0.0.1:5000

## Uruchamianie testów

```bash
pytest          # uruchom wszystkie testy
pytest -v       # tryb szczegółowy (lista testów)
```

Testy znajdują się w folderze `tests/` i działają na osobnej, tymczasowej
bazie danych, więc nie naruszają Twojej roboczej bazy `app.db`.

## Konta testowe
| login | hasło               | rola  |
|-------|---------------------|-------|
| admin | SuperTajneHaslo123  | admin |
| jan   | jan1234             | user  |
| anna  | qwerty              | user  |

## Struktura projektu
```
webapp-security-project/
├── app.py            # aplikacja Flask (trasy, logika)
├── database.py       # połączenie i inicjalizacja bazy
├── schema.sql        # schemat tabel + dane testowe
├── requirements.txt  # zależności
├── templates/        # szablony HTML (Jinja2)
└── static/           # style CSS
```

## Status (mapa drogowa)
- [x] Faza 0 – setup projektu
- [x] Faza 1 – aplikacja w wersji podatnej (SQLi + XSS)
- [x] Faza 2 – katalog ataków / scenariusz (docs/faza2_katalog_atakow.md)
- [x] Faza 3 – walidacja dwuwarstwowa + sanityzacja (wersja bezpieczna)
- [x] Faza 4 – testy jednostkowe (21 testów, folder tests/)
- [x] Faza 5 – testy penetracyjne: sqlmap + OWASP ZAP (docs/faza5_testy_penetracyjne.md)
- [ ] Faza 6 – mapowanie OWASP, raport, prezentacja

## Trasy aplikacji
| Trasa | Opis |
|-------|------|
| `/` | strona główna |
| `/vulnerable/login` | logowanie PODATNE na SQL Injection |
| `/vulnerable/comments` | komentarze PODATNE na XSS |
| `/secure/login` | logowanie odporne na SQLi (walidacja + zapytania parametryzowane) |
| `/secure/comments` | komentarze odporne na XSS (walidacja + sanityzacja + escaping) |
```
