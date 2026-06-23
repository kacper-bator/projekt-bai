-- ============================================================
--  Schemat bazy danych dla projektu "Bezpieczeństwo aplikacji
--  internetowych". Baza celowo prosta, by skupić się na
--  podatnościach SQL Injection i XSS.
-- ============================================================

DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS comments;

-- Tabela użytkowników (cel ataku SQL Injection przy logowaniu)
CREATE TABLE users (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,          -- w prawdziwej aplikacji NIGDY w jawnej postaci!
    role     TEXT NOT NULL DEFAULT 'user'
);

-- Tabela komentarzy (cel ataku XSS – treść jest wyświetlana innym użytkownikom)
CREATE TABLE comments (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    author  TEXT NOT NULL,
    content TEXT NOT NULL
);

-- Dane testowe
INSERT INTO users (username, password, role) VALUES
    ('admin', 'SuperTajneHaslo123', 'admin'),
    ('jan',   'jan1234',            'user'),
    ('anna',  'qwerty',             'user');

INSERT INTO comments (author, content) VALUES
    ('jan',  'Świetny artykuł, dziękuję!'),
    ('anna', 'Bardzo pomocne, polecam wszystkim.');
