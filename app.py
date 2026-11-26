from flask import Flask, render_template, request, jsonify
import sqlite3, os, random, threading, time
from datetime import datetime
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "healthcare.db")
MODEL_PATH = os.path.join(APP_DIR, "health_model.joblib")
app = Flask(__name__)

# DEMO ONLY: model is trained on synthetic values for demonstrating the ML workflow.
# It is not clinically validated and must not be used for diagnosis or treatment.
def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            heart_rate REAL NOT NULL,
            temperature REAL NOT NULL,
            spo2 REAL NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            created_at TEXT NOT NULL
        )""")

def train_demo_model():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    rng = np.random.default_rng(42)
    n = 3000
    hr = rng.normal(78, 17, n).clip(42, 150)
    temp = rng.normal(36.8, 0.8, n).clip(34, 41)
    spo2 = rng.normal(97, 2.3, n).clip(82, 100)
    # Synthetic demonstration labels only; deliberately simple illustrative rules.
    y = ((hr > 110) | (hr < 50) | (temp >= 38) | (spo2 < 94)).astype(int)
    X = np.column_stack([hr, temp, spo2])
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = RandomForestClassifier(n_estimators=120, random_state=42, class_weight="balanced")
    model.fit(X_train, y_train)
    score = accuracy_score(y_test, model.predict(X_test))
    joblib.dump({"model": model, "demo_accuracy": score}, MODEL_PATH)
    return {"model": model, "demo_accuracy": score}

bundle = train_demo_model()
model = bundle["model"]

def classify(hr, temp, spo2):
    pred = int(model.predict([[hr, temp, spo2]])[0])
    return "Abnormal" if pred else "Normal"

def save_reading(name, hr, temp, spo2):
    status = classify(hr, temp, spo2)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""INSERT INTO readings
            (patient_name, heart_rate, temperature, spo2, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?)""", (name, hr, temp, spo2, status, now))
    return {"patient_name": name, "heart_rate": hr, "temperature": temp,
            "spo2": spo2, "status": status, "created_at": now}

@app.route("/")
def dashboard():
    with sqlite3.connect(DB_PATH) as con:
        con.row_factory = sqlite3.Row
        patients = con.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
        latest = con.execute("SELECT * FROM readings ORDER BY id DESC LIMIT 1").fetchone()
        total = con.execute("SELECT COUNT(*) FROM readings").fetchone()[0]
        abnormal = con.execute("SELECT COUNT(*) FROM readings WHERE status='Abnormal'").fetchone()[0]
    return render_template("index.html", patients=patients, latest=latest,
                           total=total, abnormal=abnormal,
                           demo_accuracy=bundle["demo_accuracy"])

@app.route("/api/patients", methods=["POST"])
def add_patient():
    data = request.get_json(silent=True) or request.form
    name = str(data.get("name", "")).strip()
    age = data.get("age", "")
    if not name:
        return jsonify(error="Patient name is required"), 400
    try:
        age = int(age) if age else None
        if age is not None and not (0 <= age <= 120):
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify(error="Age must be between 0 and 120"), 400
    with sqlite3.connect(DB_PATH) as con:
        con.execute("INSERT INTO patients(name, age, created_at) VALUES (?, ?, ?)",
                    (name, age, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    return jsonify(ok=True)

@app.route("/api/readings", methods=["GET"])
def readings():
    with sqlite3.connect(DB_PATH) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute("SELECT * FROM readings ORDER BY id DESC LIMIT 30").fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/api/readings", methods=["POST"])
def manual_reading():
    data = request.get_json(silent=True) or {}
    try:
        name = str(data.get("patient_name", "Demo Patient")).strip() or "Demo Patient"
        hr, temp, spo2 = float(data["heart_rate"]), float(data["temperature"]), float(data["spo2"])
        if not (30 <= hr <= 220 and 30 <= temp <= 45 and 50 <= spo2 <= 100):
            raise ValueError()
    except (KeyError, ValueError, TypeError):
        return jsonify(error="Enter valid values: HR 30–220, temperature 30–45°C, SpO₂ 50–100%"), 400
    return jsonify(save_reading(name, hr, temp, spo2))

@app.route("/api/simulate", methods=["POST"])
def simulate():
    data = request.get_json(silent=True) or {}
    name = str(data.get("patient_name", "Demo Patient")).strip() or "Demo Patient"
    # Mostly normal demo readings with occasional out-of-range examples.
    if random.random() < 0.18:
        hr = random.choice([random.uniform(112, 135), random.uniform(42, 49)])
        temp = random.choice([random.uniform(38.1, 39.2), random.uniform(36.2, 37.5)])
        spo2 = random.choice([random.uniform(88, 93), random.uniform(95, 99)])
    else:
        hr, temp, spo2 = random.uniform(65, 100), random.uniform(36.2, 37.5), random.uniform(95, 99)
    return jsonify(save_reading(name, round(hr, 1), round(temp, 1), round(spo2, 1)))

@app.route("/api/summary")
def summary():
    with sqlite3.connect(DB_PATH) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute("SELECT * FROM readings ORDER BY id DESC LIMIT 20").fetchall()
    data = [dict(r) for r in rows][::-1]
    return jsonify(data)

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=True)
