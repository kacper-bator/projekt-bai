"""
app.py
------
Aplikacja demonstracyjna do projektu z bezpieczeństwa aplikacji
internetowych.

UWAGA: Ta wersja zawiera CELOWO WPROWADZONE PODATNOŚCI
(SQL Injection oraz XSS). Służą one wyłącznie jako materiał
do badań nad zabezpieczeniami na potrzeby projektu zaliczeniowego.
Aplikacja działa lokalnie i nie powinna być wystawiana do internetu.

Trasy (routes):
  /                       -> strona główna
  /vulnerable/login       -> logowanie PODATNE na SQL Injection
  /vulnerable/comments    -> komentarze PODATNE na XSS
"""

from flask import Flask, request, render_template, redirect, url_for
from database import get_connection, init_db
import os

app = Flask(__name__)

# Jeśli baza nie istnieje, utwórz ją przy starcie.
if not os.path.exists(os.path.join(os.path.dirname(__file__), "app.db")):
    init_db()


# ------------------------------------------------------------------
#  Strona główna
# ------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


# ==================================================================
#  WERSJA PODATNA
# ==================================================================

# ------------------------------------------------------------------
#  1) Logowanie podatne na SQL Injection
# ------------------------------------------------------------------
@app.route("/vulnerable/login", methods=["GET", "POST"])
def vulnerable_login():
    message = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # !!! PODATNOŚĆ: dane od użytkownika są wklejane wprost do
        #     zapytania SQL. Atakujący może zmienić logikę zapytania.
        query = (
            "SELECT * FROM users "
            f"WHERE username = '{username}' AND password = '{password}'"
        )

        conn = get_connection()
        try:
            # executescript NIE jest tu używany, ale przy sklejaniu
            # stringów atakujący i tak panuje nad treścią zapytania.
            user = conn.execute(query).fetchone()
        except Exception as e:
            user = None
            message = f"Błąd zapytania: {e}"
        finally:
            conn.close()

        if user:
            message = f"Zalogowano jako: {user['username']} (rola: {user['role']})"
        elif message is None:
            message = "Błędny login lub hasło."

        # Pokazujemy też wykonane zapytanie - przydatne w raporcie/demie.
        return render_template(
            "login.html", mode="vulnerable", message=message, executed_query=query
        )

    return render_template("login.html", mode="vulnerable", message=None)


# ------------------------------------------------------------------
#  2) Komentarze podatne na XSS
# ------------------------------------------------------------------
@app.route("/vulnerable/comments", methods=["GET", "POST"])
def vulnerable_comments():
    if request.method == "POST":
        author = request.form.get("author", "anonim")
        content = request.form.get("content", "")

        # !!! PODATNOŚĆ: zapisujemy treść bez żadnej walidacji
        #     ani sanityzacji. W szablonie zostanie wyświetlona
        #     "surowo" (filtr |safe), co umożliwia stored XSS.
        conn = get_connection()
        conn.execute(
            "INSERT INTO comments (author, content) VALUES (?, ?)",
            (author, content),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("vulnerable_comments"))

    conn = get_connection()
    comments = conn.execute("SELECT * FROM comments ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("comments.html", mode="vulnerable", comments=comments)


if __name__ == "__main__":
    # debug=True ułatwia pracę; w produkcji zawsze False.
    app.run(host="127.0.0.1", port=5000, debug=True)
