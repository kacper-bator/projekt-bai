# Faza 2 – Katalog ataków (scenariusz testów penetracyjnych)

Dokument zawiera uporządkowany zestaw ładunków (payloadów) używanych
do testowania podatności aplikacji. Każdy wpis opisuje: cel, payload,
mechanizm działania oraz oczekiwany rezultat na wersji **podatnej**
i **zabezpieczonej**.

Dokument pełni podwójną rolę:
1. materiał merytoryczny do raportu (opis podatności i wektorów ataku),
2. scenariusz do sesji zrzutów ekranu – wystarczy iść payload po payloadzie.

> Wszystkie testy wykonywane są wyłącznie przeciw własnej aplikacji,
> uruchomionej lokalnie (127.0.0.1), zgodnie z zasadami etycznego pentestingu.

---

## A. SQL Injection (logowanie)

Cel: formularz `/...//login`, pola `username` i `password`.
Podatność wynika ze sklejania zapytania SQL z danych użytkownika.

Zapytanie bazowe w wersji podatnej:
```sql
SELECT * FROM users WHERE username = '<username>' AND password = '<password>'
```

### A1 – Wstrzyknięcie komentarza (ominięcie hasła)
- **Pole:** username
- **Payload:** `admin' -- `
- **Powstałe zapytanie:**
  `SELECT * FROM users WHERE username = 'admin' -- ' AND password = '...'`
- **Mechanizm:** `--` rozpoczyna komentarz SQL; reszta warunku (sprawdzanie
  hasła) zostaje zignorowana. Logujemy się jako `admin` bez znajomości hasła.
- **Wersja podatna:** zalogowano jako admin (rola: admin).
- **Wersja zabezpieczona:** „Błędny login lub hasło" – payload traktowany
  jako zwykły tekst loginu, którego nie ma w bazie.

### A2 – Warunek zawsze prawdziwy (OR 1=1)
- **Pole:** password
- **Payload:** `' OR '1'='1`
- **Powstałe zapytanie:**
  `... WHERE username = '...' AND password = '' OR '1'='1'`
- **Mechanizm:** warunek `'1'='1'` jest zawsze prawdziwy, więc całość zwraca
  wiersze niezależnie od hasła. Aplikacja zwykle bierze pierwszego użytkownika.
- **Wersja podatna:** logowanie się udaje.
- **Wersja zabezpieczona:** logowanie odrzucone.

### A3 – Wymuszenie konkretnego konta
- **Pole:** username
- **Payload:** `' OR username='admin' -- `
- **Mechanizm:** jawne wskazanie konta admina + zakomentowanie reszty.
  Pokazuje, że atakujący może celować w konkretne, uprzywilejowane konto.
- **Wersja podatna:** logowanie jako admin.
- **Wersja zabezpieczona:** odrzucone.

### A4 (rozszerzenie) – Próba UNION (ekstrakcja danych)
- **Pole:** username
- **Payload:** `' UNION SELECT 1, username, password, role FROM users -- `
- **Mechanizm:** `UNION` dokleja wyniki dodatkowego zapytania; przy podatnym
  kodzie pozwala wyciągnąć dane z innych kolumn/tabel. Dobre do pokazania,
  że SQLi to nie tylko ominięcie logowania, ale i wyciek danych.
- **Wersja podatna:** możliwy wyciek loginów/haseł.
- **Wersja zabezpieczona:** odrzucone (zapytanie parametryzowane nie pozwala
  zmienić struktury polecenia).

---

## B. Cross-Site Scripting – XSS (komentarze)

Cel: formularz `/...//comments`, pole `content`.
Podatność typu **stored XSS** – treść zapisana w bazie jest wyświetlana
wszystkim użytkownikom odwiedzającym stronę.

### B1 – Klasyczny alert
- **Payload:** `<script>alert('XSS')</script>`
- **Mechanizm:** przeglądarka interpretuje wstrzyknięty znacznik `<script>`
  jako kod do wykonania, zamiast jako tekst.
- **Wersja podatna:** wyskakuje okno alertu przy każdym otwarciu strony.
- **Wersja zabezpieczona:** treść wyświetlana jako zwykły tekst
  (`&lt;script&gt;...`), kod się nie wykonuje.

### B2 – XSS przez atrybut obrazka (omija prosty filtr na <script>)
- **Payload:** `<img src=x onerror="alert('XSS2')">`
- **Mechanizm:** błąd ładowania obrazka wywołuje `onerror`. Pokazuje, że
  filtrowanie wyłącznie słowa „script" jest niewystarczające – wektorów XSS
  jest wiele.
- **Wersja podatna:** wykonuje się skrypt.
- **Wersja zabezpieczona:** treść zescapowana / oczyszczona, brak wykonania.

### B3 – Kradzież ciasteczek (demonstracja realnego zagrożenia)
- **Payload:** `<script>document.title=document.cookie</script>`
  (bezpieczny odpowiednik pokazowy zamiast wysyłania danych na zewnątrz)
- **Mechanizm:** w realnym ataku skrypt odczytałby `document.cookie`
  (np. token sesji) i wysłał go na serwer atakującego. Tutaj jedynie
  pokazujemy, że skrypt ma dostęp do danych strony.
- **Wersja podatna:** skrypt ma dostęp do kontekstu strony.
- **Wersja zabezpieczona:** brak wykonania kodu.

### B4 – Zniekształcenie strony (defacement)
- **Payload:** `<h1 style="color:red">Strona zhakowana</h1>`
- **Mechanizm:** wstrzyknięty HTML zmienia wygląd strony dla wszystkich.
- **Wersja podatna:** nagłówek pojawia się na stronie.
- **Wersja zabezpieczona:** wyświetlony jako tekst.

---

## C. Tabela zbiorcza wyników (do raportu)

| ID | Podatność | Payload (skrót)                    | Podatna | Zabezpieczona |
|----|-----------|------------------------------------|---------|---------------|
| A1 | SQLi      | `admin' -- `                       | ✗ obejście | ✓ zablokowane |
| A2 | SQLi      | `' OR '1'='1`                      | ✗ obejście | ✓ zablokowane |
| A3 | SQLi      | `' OR username='admin' -- `        | ✗ obejście | ✓ zablokowane |
| A4 | SQLi      | `' UNION SELECT ... -- `           | ✗ wyciek   | ✓ zablokowane |
| B1 | XSS       | `<script>alert('XSS')</script>`    | ✗ exec     | ✓ zablokowane |
| B2 | XSS       | `<img src=x onerror=...>`          | ✗ exec     | ✓ zablokowane |
| B3 | XSS       | `<script>...cookie...</script>`    | ✗ exec     | ✓ zablokowane |
| B4 | XSS       | `<h1>Strona zhakowana</h1>`        | ✗ exec     | ✓ zablokowane |

(✗ = atak skuteczny, ✓ = atak odparty – do uzupełnienia zrzutami ekranu.)

---

## D. Mapowanie na OWASP

- **SQL Injection** → OWASP Top 10 (2021): **A03:2021 – Injection**.
- **XSS** → również **A03:2021 – Injection** (XSS został w 2021 połączony
  z kategorią Injection).
- Materiały referencyjne do raportu:
  - OWASP Top 10: https://owasp.org/Top10/
  - OWASP SQL Injection Prevention Cheat Sheet
  - OWASP XSS Prevention Cheat Sheet
  - OWASP ASVS (Application Security Verification Standard) – sekcje
    walidacji danych wejściowych i kodowania wyjścia.

---

## E. Jak prowadzić sesję zrzutów ekranu (po zbudowaniu wersji bezpiecznej)

Dla każdego wiersza z tabeli C wykonaj dwa zrzuty:
1. Uruchom payload na trasie `/vulnerable/...` → uchwyć skutek (alert,
   zalogowanie, zmieniony wygląd).
2. Uruchom ten sam payload na trasie `/secure/...` → uchwyć brak skutku
   (komunikat o błędzie / tekst zamiast kodu).

Nazewnictwo plików ułatwiające pracę: `A1_vuln.png`, `A1_secure.png`, itd.
Wklejone parami do raportu tworzą czytelny dowód skuteczności zabezpieczeń.
