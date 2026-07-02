from flask import Flask, request, jsonify, session
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"
CORS(app, supports_credentials=True)

# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------- SIGNUP ----------
@app.route("/signup", methods=["POST"])
def signup():
    data = request.json
    username = data["username"]
    password = data["password"]

    try:
        conn = sqlite3.connect("users.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        return jsonify({"message": "User created"})
    except:
        return jsonify({"error": "User already exists"}), 400

# ---------- LOGIN ----------
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data["username"]
    password = data["password"]

    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    user = cur.fetchone()

    if user:
        session["user"] = username
        return jsonify({"message": "Login success"})
    else:
        return jsonify({"error": "Invalid credentials"}), 401

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return jsonify({"message": "Logged out"})

# ---------- PROTECTED ROUTE ----------
@app.route("/check-auth")
def check_auth():
    if "user" in session:
        return jsonify({"user": session["user"]})
    return jsonify({"error": "Unauthorized"}), 401


if __name__ == "__main__":
    app.run(debug=True)