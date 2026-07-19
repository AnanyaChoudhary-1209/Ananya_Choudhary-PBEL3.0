from flask import Flask, render_template, request
import joblib
import numpy as np
import sqlite3
from datetime import datetime

app = Flask(__name__)

def create_database():

    conn = sqlite3.connect("fraudshield.db")

    cursor = conn.cursor()

    cursor.execute("""

        CREATE TABLE IF NOT EXISTS transactions(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            date TEXT,

            prediction TEXT,

            confidence REAL,

            fraud_probability REAL,

            risk TEXT

        )

    """)

    conn.commit()

    conn.close()

# Load the trained model
model = joblib.load("model/fraud_model.pkl")


# Home Page
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/dashboard")
def dashboard():

    conn = sqlite3.connect("fraudshield.db")
    cursor = conn.cursor()

    # Total predictions
    cursor.execute("SELECT COUNT(*) FROM transactions")
    total = cursor.fetchone()[0]

    # Legitimate
    cursor.execute("SELECT COUNT(*) FROM transactions WHERE prediction LIKE '%Legitimate%'")
    legitimate = cursor.fetchone()[0]

    # Fraud
    cursor.execute("SELECT COUNT(*) FROM transactions WHERE prediction LIKE '%Fraud%'")
    fraud = cursor.fetchone()[0]

    conn.close()

    if total == 0:
        detection_rate = 0
    else:
        detection_rate = round((fraud / total) * 100, 1)

    return render_template(
        "dashboard.html",
        total=total,
        legitimate=legitimate,
        fraud=fraud,
        detection_rate=detection_rate
    )


@app.route("/history")
def history():

    conn = sqlite3.connect("fraudshield.db")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT date, prediction, confidence,
               fraud_probability, risk
        FROM transactions
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    conn.close()

    return render_template(
        "history.html",
        records=records
    )


@app.route("/report")
def report():

    conn = sqlite3.connect("fraudshield.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM transactions")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM transactions WHERE prediction LIKE '%Legitimate%'")
    legitimate = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM transactions WHERE prediction LIKE '%Fraud%'")
    fraud = cursor.fetchone()[0]

    cursor.execute("SELECT date FROM transactions ORDER BY id DESC LIMIT 1")
    row = cursor.fetchone()

    last_prediction = row[0] if row else "No Predictions"

    conn.close()

    if total == 0:
        fraud_percent = 0
        safe_percent = 0
    else:
        fraud_percent = round((fraud/total)*100,1)
        safe_percent = round((legitimate/total)*100,1)

    return render_template(
        "report.html",
        total=total,
        legitimate=legitimate,
        fraud=fraud,
        fraud_percent=fraud_percent,
        safe_percent=safe_percent,
        last_prediction=last_prediction
    )

@app.route("/about")
def about():

    return render_template("about.html")


# Prediction Page
@app.route("/predict", methods=["GET", "POST"])
def predict():
  

    # If user opens the page
    if request.method == "GET":
        return render_template("predict.html")

    # -------------------------
    # Read all input values
    # -------------------------

    features = []

    # Time
    features.append(float(request.form["Time"]))

    # V1 to V28
    for i in range(1, 29):
        features.append(float(request.form[f"V{i}"]))

    # Amount
    features.append(float(request.form["Amount"]))

    # -------------------------
    # Convert into NumPy array
    # -------------------------

    input_data = np.array(features).reshape(1, -1)

    # -------------------------
    # Predict
    # -------------------------

    prediction = model.predict(input_data)

    probability = model.predict_proba(input_data)

    safe_probability = probability[0][0] * 100
    fraud_probability = probability[0][1] * 100

    if prediction[0] == 0:
        confidence = safe_probability
    else:
        confidence = fraud_probability

    fraud_probability = probability[0][1] * 100

    confidence = max(probability[0]) * 100

    if fraud_probability >= 80:
        risk = "🔴 High Risk"

    elif fraud_probability >= 50:
        risk = "🟡 Medium Risk"

    else:
        risk = "🟢 Low Risk"

    # Confidence Score
    confidence = max(probability[0]) * 100

    print("=" * 50)
    print("Input Data:")
    print(input_data)

    print("Prediction:", prediction)
    print("Probability:", probability)
    print("Fraud Probability:", fraud_probability)
    print("Confidence:", confidence)
    print("=" * 50)

    # -------------------------
    # Display Result
    # -------------------------

    if prediction[0] == 0:
        result = "✅ Legitimate Transaction"
        message = "This transaction appears safe and does not show signs of fraud."
    else:
        result = "🚨 Fraudulent Transaction"
        message = "Warning! This transaction appears suspicious."

    # -------------------------
    # Save Prediction to Database
    # -------------------------

    conn = sqlite3.connect("fraudshield.db")

    cursor = conn.cursor()

    cursor.execute("""

    INSERT INTO transactions
    (date, prediction, confidence, fraud_probability, risk)

    VALUES (?, ?, ?, ?, ?)

    """,

    (

    datetime.now().strftime("%d-%m-%Y %H:%M:%S"),

    result,

    round(confidence, 2),

    round(fraud_probability, 2),

    risk

    )

    )

    conn.commit()

    conn.close()

    return render_template(
    "result.html",
    result=result,
    message=message,
    confidence=round(confidence, 2),
    risk=risk
)
  
create_database()

if __name__ == "__main__":
    app.run(debug=True)