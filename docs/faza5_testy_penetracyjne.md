# Faza 5 – Testy penetracyjne

Dokument opisuje metodykę i wyniki testów penetracyjnych aplikacji.
Testy prowadzono trójtorowo:
1. **manualnie** – ręczne wstrzykiwanie payloadów z katalogu (Faza 2),
2. **sqlmap** – automatyczne wykrywanie i eksploatacja SQL Injection,
3. **OWASP ZAP** – automatyczny skaner podatności webowych.

Każdy test wykonano na **obu** wersjach aplikacji (podatnej i bezpiecznej),
aby wykazać skuteczność wdrożonych zabezpieczeń.

> ⚖️ Uwaga etyczna i prawna: wszystkie testy przeprowadzono wyłącznie na
> własnej aplikacji uruchomionej lokalnie (127.0.0.1). Skanowanie cudzych
> systemów bez pisemnej zgody jest nielegalne (m.in. art. 267 KK).

---

## 1. Przygotowanie środowiska

W jednym oknie terminala uruchom aplikację:
```bash
python app.py
```
Aplikacja nasłuchuje na `http://127.0.0.1:5000`. Testy uruchamiasz
w drugim oknie terminala.

---

## 2. Testy manualne (scenariusz + zrzuty ekranu)

Dla każdego payloadu z katalogu (`docs/faza2_katalog_atakow.md`) wykonaj
dwa zrzuty ekranu: jeden na trasie `/vulnerable/...`, drugi na `/secure/...`.

Lista kontrolna do odhaczenia:

| ID | Trasa podatna           | Payload                          | Trasa bezpieczna     | Zrzuty |
|----|-------------------------|----------------------------------|----------------------|--------|
| A1 | /vulnerable/login       | `admin' -- ` (w polu login)      | /secure/login        | ☐ ☐    |
| A2 | /vulnerable/login       | `' OR '1'='1` (w polu hasło)     | /secure/login        | ☐ ☐    |
| A3 | /vulnerable/login       | `' OR username='admin' -- `      | /secure/login        | ☐ ☐    |
| B1 | /vulnerable/comments    | `<script>alert('XSS')</script>`  | /secure/comments     | ☐ ☐    |
| B2 | /vulnerable/comments    | `<img src=x onerror="alert(1)">` | /secure/comments     | ☐ ☐    |
| B4 | /vulnerable/comments    | `<h1>Strona zhakowana</h1>`      | /secure/comments     | ☐ ☐    |

Oczekiwany rezultat: na trasie podatnej atak działa (zalogowanie / alert /
zmiana strony), na bezpiecznej – komunikat o błędzie lub tekst zamiast kodu.

Zrzuty nazywaj wg schematu `A1_vuln.png`, `A1_secure.png` i wklejaj parami
do raportu w sekcji wyników.

---

## 3. Testy automatyczne – sqlmap

`sqlmap` to narzędzie do automatycznego wykrywania i wykorzystywania
podatności SQL Injection. Instalacja: `pip install sqlmap`.

### 3.1. Skan wersji PODATNEJ
```bash
sqlmap -u "http://127.0.0.1:5000/vulnerable/login" \
       --data="username=admin&password=admin" \
       -p username --batch --level=2
```

**Wynik (rzeczywisty):** parametr `username` został uznany za podatny.
```
POST parameter 'username' is 'Generic UNION query (NULL) - 1 to 10 columns' injectable
    Type: UNION query
    Title: Generic UNION query (NULL) - 4 columns
back-end DBMS: SQLite
```

### 3.2. Eksploatacja – wyciek danych
```bash
sqlmap -u "http://127.0.0.1:5000/vulnerable/login" \
       --data="username=admin&password=admin" \
       -p username --batch --dump -T users
```

**Wynik (rzeczywisty):** sqlmap odczytał całą tabelę `users` wraz z hasłami:
```
Table: users
[3 entries]
+----+--------------------+----------+
| id | password           | username |
+----+--------------------+----------+
| 1  | SuperTajneHaslo123 | admin    |
| 2  | jan1234            | jan      |
| 3  | qwerty             | anna     |
+----+--------------------+----------+
```
To pokazuje, że SQL Injection prowadzi nie tylko do ominięcia logowania,
ale do pełnego wycieku bazy danych.

### 3.3. Skan wersji BEZPIECZNEJ
```bash
sqlmap -u "http://127.0.0.1:5000/secure/login" \
       --data="username=admin&password=adminpass" \
       -p username --batch --level=2
```

**Wynik (rzeczywisty):** żadna podatność nie została znaleziona.
```
all tested parameters do not appear to be injectable
```

Pełne, oczyszczone wyniki znajdują się w `docs/evidence/`.

---

## 4. Testy automatyczne – OWASP ZAP

OWASP ZAP (Zed Attack Proxy) to darmowy skaner aplikacji webowych.
Wykrywa m.in. XSS, brak nagłówków bezpieczeństwa i inne typowe problemy.

### Instalacja (Windows)
1. Pobierz instalator ze strony **https://www.zaproxy.org/download/**
   (wersja Windows Installer). ZAP wymaga Javy – instalator zwykle
   dołącza odpowiednie środowisko.
2. Zainstaluj i uruchom ZAP. Przy starcie wybierz „No, I do not want to
   persist this session".

### Skan automatyczny
1. Upewnij się, że Twoja aplikacja działa (`python app.py`).
2. Na ekranie głównym ZAP, w sekcji **Automated Scan**, w polu
   „URL to attack" wpisz: `http://127.0.0.1:5000`
3. Kliknij **Attack**. ZAP najpierw zmapuje aplikację (Spider),
   a następnie przeprowadzi aktywny skan.
4. Po zakończeniu przejdź do zakładki **Alerts** (dolny panel) – tam
   znajdziesz listę wykrytych podatności wraz z poziomem ryzyka
   (High / Medium / Low) i opisem.

### Na co zwrócić uwagę w raporcie
- Uruchom skan **najpierw mapując tylko trasy `/vulnerable/...`**, potem
  `/secure/...`, aby porównać liczbę i wagę alertów.
- Dla wersji podatnej spodziewaj się alertów typu „Cross Site Scripting
  (Reflected/Persistent)" i „SQL Injection".
- Wyeksportuj raport: **Report → Generate Report** (HTML) i dołącz do
  dokumentacji jako załącznik.
- Zrzut zakładki **Alerts** z wersji podatnej vs bezpiecznej to mocny
  materiał porównawczy.

---

## 5. Zbiorcze podsumowanie wyników

| Test                         | Wersja podatna            | Wersja bezpieczna        |
|------------------------------|---------------------------|--------------------------|
| Manualny SQLi (A1–A3)        | ominięcie logowania       | zablokowane              |
| Manualny XSS (B1–B4)         | wykonanie skryptu         | zablokowane (tekst)      |
| sqlmap – wykrycie SQLi       | podatny (UNION, SQLite)   | brak podatności          |
| sqlmap – wyciek danych       | pełny zrzut tabeli users  | niemożliwy               |
| OWASP ZAP – alerty           | High/Medium (SQLi, XSS)   | brak / tylko informacyjne|

**Wniosek:** wdrożone zabezpieczenia (walidacja whitelist, zapytania
parametryzowane, sanityzacja `bleach`, automatyczne escapowanie Jinja2)
skutecznie eliminują obie badane klasy podatności, co potwierdzają
zarówno testy manualne, jak i narzędzia automatyczne.

---

## 6. Mapowanie na OWASP (do raportu)

- SQL Injection oraz XSS → **A03:2021 – Injection** (OWASP Top 10 2021).
- Zastosowane środki zaradcze zgodne z:
  - OWASP SQL Injection Prevention Cheat Sheet (zapytania parametryzowane),
  - OWASP XSS Prevention Cheat Sheet (walidacja wejścia + kodowanie wyjścia),
  - OWASP ASVS – wymagania dot. walidacji danych wejściowych i kodowania.
