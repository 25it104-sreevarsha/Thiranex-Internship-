from flask import Flask, render_template, request, redirect, session, url_for
from flask_bcrypt import Bcrypt
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"

bcrypt = Bcrypt(app)

# =========================
# DATABASE SETUP
# =========================

folder_path = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(folder_path, "users.db")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

conn.commit()
conn.close()

# =========================
# HOME PAGE
# =========================

@app.route("/")
def index():

    if "user" in session:
        return render_template("index.html", user=session["user"])

    return redirect(url_for("login"))

# =========================
# REGISTER
# =========================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        # Basic Input Validation
        if len(username) < 3 or len(password) < 6:
            return "Username or Password too short!"

        hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            # Parameterized Query prevents SQL Injection
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hashed_password)
            )

            conn.commit()
            conn.close()

            return redirect(url_for("login"))

        except:
            return "Username already exists!"

    return render_template("register.html")

# =========================
# LOGIN
# =========================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )

        user = cursor.fetchone()

        conn.close()

        if user and bcrypt.check_password_hash(user[2], password):

            session["user"] = username

            return redirect(url_for("index"))

        else:
            return "Invalid Username or Password!"

    return render_template("login.html")

# =========================
# LOGOUT
# =========================

@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect(url_for("login"))

# =========================
# RUN APPLICATION
# =========================

if __name__ == "__main__":
    app.run(debug=True)