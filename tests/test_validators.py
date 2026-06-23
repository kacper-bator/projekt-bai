"""
test_validators.py
------------------
Testy jednostkowe warstwy walidacji i sanityzacji (validators.py).
To "czyste" testy jednostkowe – sprawdzają pojedyncze funkcje,
bez bazy danych i bez serwera.

Uruchomienie: pytest
"""

import validators


# ---------------------- WALIDACJA LOGINU ----------------------

def test_login_poprawny_przechodzi():
    ok, err = validators.validate_username("admin")
    assert ok is True
    assert err is None


def test_login_z_payloadem_sqli_odrzucony():
    # Klasyczny payload SQLi nie spełnia whitelisty znaków.
    ok, _ = validators.validate_username("admin' -- ")
    assert ok is False


def test_login_za_krotki_odrzucony():
    ok, _ = validators.validate_username("ab")  # < 3 znaki
    assert ok is False


def test_login_ze_spacja_odrzucony():
    ok, _ = validators.validate_username("jan kowalski")
    assert ok is False


# ---------------------- WALIDACJA HASŁA -----------------------

def test_haslo_o_poprawnej_dlugosci():
    ok, err = validators.validate_password("haslo123")
    assert ok is True
    assert err is None


def test_haslo_za_krotkie():
    ok, _ = validators.validate_password("ab")
    assert ok is False


# --------------------- WALIDACJA AUTORA -----------------------

def test_autor_poprawny():
    ok, _ = validators.validate_author("Anna Nowak")
    assert ok is True


def test_autor_z_cyframi_odrzucony():
    ok, _ = validators.validate_author("haker123")
    assert ok is False


# --------------------- WALIDACJA TREŚCI -----------------------

def test_tresc_pusta_odrzucona():
    ok, _ = validators.validate_content("   ")
    assert ok is False


def test_tresc_za_dluga_odrzucona():
    ok, _ = validators.validate_content("x" * 501)  # limit to 500
    assert ok is False


# ----------------------- SANITYZACJA --------------------------

def test_sanityzacja_usuwa_script():
    out = validators.sanitize_comment("<script>alert('x')</script>")
    assert "<script>" not in out      # niebezpieczny tag zniknął
    assert "alert" in out             # nieszkodliwy tekst pozostał


def test_sanityzacja_usuwa_img_onerror():
    out = validators.sanitize_comment('<img src=x onerror="alert(1)">')
    assert "onerror" not in out
    assert "<img" not in out


def test_sanityzacja_zostawia_zwykly_tekst():
    tekst = "Bardzo dobry artykul, dziekuje!"
    assert validators.sanitize_comment(tekst) == tekst
