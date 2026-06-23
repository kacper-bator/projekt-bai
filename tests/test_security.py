"""
test_security.py
----------------
Testy sprawdzające zachowanie aplikacji jako całości (trasy HTTP).
Dowodzą DWÓCH rzeczy naraz:
  1. wersja PODATNA faktycznie jest podatna (atak przechodzi),
  2. wersja ZABEZPIECZONA odpiera ten sam atak,
przy czym poprawna funkcjonalność nadal działa.

To automatyczne potwierdzenie tezy całego projektu.
Uruchomienie: pytest
"""


# ============== SQL INJECTION ==============

def test_podatne_logowanie_jest_podatne(client):
    """Na wersji podatnej payload SQLi loguje jako admin bez hasła."""
    r = client.post("/vulnerable/login",
                    data={"username": "admin' -- ", "password": "cokolwiek"})
    assert "Zalogowano jako: admin" in r.get_data(as_text=True)


def test_bezpieczne_logowanie_blokuje_payload_w_loginie(client):
    """Walidacja loginu odrzuca payload 'admin' -- '."""
    r = client.post("/secure/login",
                    data={"username": "admin' -- ", "password": "cokolwiek"})
    assert "Zalogowano" not in r.get_data(as_text=True)


def test_bezpieczne_logowanie_blokuje_or_injection(client):
    """Login ma poprawny format, ale payload SQLi w haśle (dozwolona długość)
    również nie działa – dzięki zapytaniu parametryzowanemu."""
    r = client.post("/secure/login",
                    data={"username": "admin", "password": "' OR '1'='1"})
    assert "Zalogowano" not in r.get_data(as_text=True)


def test_bezpieczne_logowanie_dziala_dla_poprawnych_danych(client):
    """Zabezpieczenia nie psują normalnego logowania."""
    r = client.post("/secure/login",
                    data={"username": "admin", "password": "SuperTajneHaslo123"})
    assert "Zalogowano jako: admin" in r.get_data(as_text=True)


# ============== XSS ==============

def test_podatne_komentarze_wykonuja_xss(client):
    """Na wersji podatnej skrypt trafia do HTML w surowej postaci."""
    client.post("/vulnerable/comments",
                data={"author": "haker", "content": "<script>alert(1)</script>"})
    r = client.get("/vulnerable/comments")
    assert "<script>alert(1)" in r.get_data(as_text=True)


def test_bezpieczne_komentarze_blokuja_xss(client):
    """Na wersji bezpiecznej skrypt zostaje zsanityzowany – nie wykona się."""
    client.post("/secure/comments",
                data={"author": "haker", "content": "<script>alert(1)</script>"})
    r = client.get("/secure/comments")
    body = r.get_data(as_text=True)
    assert "<script>alert(1)" not in body


def test_bezpieczne_komentarze_blokuja_img_onerror(client):
    """Wektor XSS przez atrybut onerror również jest blokowany."""
    client.post("/secure/comments",
                data={"author": "haker", "content": '<img src=x onerror="alert(1)">'})
    r = client.get("/secure/comments")
    assert "onerror" not in r.get_data(as_text=True)


def test_bezpieczne_komentarze_dzialaja_dla_poprawnych_danych(client):
    """Normalny komentarz przechodzi i jest widoczny na liście."""
    client.post("/secure/comments",
                data={"author": "Jan", "content": "Bardzo dobry wpis"})
    r = client.get("/secure/comments")
    assert "Bardzo dobry wpis" in r.get_data(as_text=True)
