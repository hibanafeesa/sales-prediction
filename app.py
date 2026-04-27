from flask import Flask, render_template, request, jsonify, session, redirect
import sqlite3, pickle
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

# LOAD MODEL
model = pickle.load(open("sales_model.pkl", "rb"))

# DATABASE
def get_db():
    conn = sqlite3.connect("sales_data.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()

    # USERS TABLE
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    # PREDICTIONS TABLE
    conn.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            marketing REAL,
            visits REAL,
            price REAL,
            predicted_sales REAL,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()

init_db()

# REGISTER
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        conn = get_db()
        try:
            conn.execute("INSERT INTO users (username, password) VALUES (?,?)", (u,p))
            conn.commit()
            conn.close()
            return redirect("/login")
        except:
            return render_template("register.html", error="User already exists")

    return render_template("register.html")

# LOGIN
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE username=? AND password=?", (u,p)).fetchone()
        conn.close()

        if user:
            session["user"] = u
            return redirect("/")
        else:
            return render_template("login.html", error="Invalid login")

    return render_template("login.html")

# LOGOUT
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

# HOME
@app.route("/")
def home():
    if "user" not in session:
        return redirect("/login")
    return render_template("landing.html")

# PREDICT
@app.route("/predict", methods=["POST"])
def predict():
    if "user" not in session:
        return redirect("/login")

    marketing = float(request.form["marketing"])
    visits = float(request.form["visits"])
    price = float(request.form["price"])

    pred = model.predict([[marketing, visits, price]])[0]
    sales = max(100, round(pred,2))

    insights = []
    if sales < 2000:
        insights.append("⚠️ Increase marketing for better results")
    if price > 1500:
        insights.append("💡 High price may reduce demand")
    if visits < 100:
        insights.append("🚀 Improve traffic")

    conn = get_db()
    conn.execute("""
        INSERT INTO predictions (marketing, visits, price, predicted_sales, created_at)
        VALUES (?,?,?,?,?)
    """,(marketing, visits, price, sales, datetime.now()))
    conn.commit()
    conn.close()

    return render_template("landing.html", prediction=sales, insights=insights)

# CHART DATA
@app.route("/chart-data")
def chart():
    conn = get_db()
    rows = conn.execute("SELECT * FROM predictions").fetchall()
    conn.close()

    return jsonify({
        "labels":[r["created_at"] for r in rows],
        "sales":[r["predicted_sales"] for r in rows],
        "marketing":[r["marketing"] for r in rows]
    })

# DASHBOARD
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")
    return render_template("dashboard.html")

if __name__ == "__main__":
    app.run(debug=True)