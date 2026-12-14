# app.py
# Flask web application for Student Performance Prediction

import logging

import joblib
import numpy as np
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

# Print log messages to the console so "docker logs" can show them
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("student-app")

# Load the trained model that was created by train_model.py
model = joblib.load("model.pkl")
logger.info("Model loaded successfully from model.pkl")

# Allowed range for each input: (minimum, maximum, label)
LIMITS = {
    "study_hours": (0, 24, "Study hours per day"),
    "attendance": (0, 100, "Attendance (%)"),
    "previous_score": (0, 100, "Previous score"),
}

# A final score of 50 or more counts as a pass
PASS_MARK = 50

PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Student Performance Prediction</title>
  <style>
    body { font-family: Arial, sans-serif; background: #f4f6f8; margin: 0; padding: 30px; color: #333; }
    .container { max-width: 500px; margin: 0 auto; background: white; padding: 25px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15); }
    h1 { margin-top: 0; font-size: 1.6rem; }
    label { display: block; margin-top: 15px; font-weight: bold; }
    input { width: 100%; padding: 10px; margin-top: 5px; border: 1px solid #ccc; border-radius: 5px; box-sizing: border-box; }
    button { margin-top: 20px; padding: 10px 18px; border: none; border-radius: 5px; background: #2563eb; color: white; font-size: 15px; cursor: pointer; }
    button:hover { background: #1d4ed8; }
    .result { margin-top: 20px; padding: 15px; border-radius: 6px; background: #dcfce7; color: #166534; }
    .result.fail { background: #fee2e2; color: #991b1b; }
    .error { margin-top: 20px; padding: 12px; border-radius: 6px; background: #fee2e2; color: #991b1b; }
    .note { margin-top: 25px; font-size: 0.85rem; color: #666; }
  </style>
</head>
<body>
  <div class="container">
    <h1>Student Performance Prediction</h1>
    <p>Enter the student details to predict the final score.</p>

    <form method="post" action="/">
      <label for="study_hours">Study hours per day (0 to 24)</label>
      <input type="number" step="any" id="study_hours" name="study_hours" value="{{ values.study_hours }}" required>

      <label for="attendance">Attendance in percent (0 to 100)</label>
      <input type="number" step="any" id="attendance" name="attendance" value="{{ values.attendance }}" required>

      <label for="previous_score">Previous exam score (0 to 100)</label>
      <input type="number" step="any" id="previous_score" name="previous_score" value="{{ values.previous_score }}" required>

      <button type="submit">Predict</button>
    </form>

    {% if error %}
      <div class="error">{{ error }}</div>
    {% endif %}

    {% if result %}
      <div class="result {{ 'fail' if result.label == 'Fail' else '' }}">
        <strong>Predicted final score: {{ result.score }}</strong><br>
        Prediction: {{ result.label }}
      </div>
    {% endif %}

    <p class="note">REST API: send a POST request with JSON to <code>/predict</code>.</p>
  </div>
</body>
</html>
"""


def parse_inputs(raw):
    """Check the three input values. Return (data, error_message)."""
    data = {}
    for key, (low, high, label) in LIMITS.items():
        try:
            value = float(raw.get(key))
        except (TypeError, ValueError):
            return None, f"{label} must be a number."
        if not low <= value <= high:
            return None, f"{label} must be between {low} and {high}."
        data[key] = value
    return data, None


def predict_score(study_hours, attendance, previous_score):
    """Use the trained model to predict the final score (0 to 100)."""
    features = np.array([[study_hours, attendance, previous_score]])
    score = float(model.predict(features)[0])
    score = max(0.0, min(100.0, score))
    return round(score, 2)


def label_for(score):
    return "Pass" if score >= PASS_MARK else "Fail"


@app.route("/", methods=["GET", "POST"])
def index():
    """Web page with a form that returns a prediction."""
    values = {"study_hours": "", "attendance": "", "previous_score": ""}
    result = None
    error = None

    if request.method == "POST":
        values = {key: request.form.get(key, "").strip() for key in values}
        data, error = parse_inputs(values)
        if error is None:
            score = predict_score(**data)
            result = {"score": score, "label": label_for(score)}
            logger.info("Web prediction: input=%s score=%s result=%s", data, score, result["label"])
        else:
            logger.warning("Invalid input from web form: %s", error)

    return render_template_string(PAGE, values=values, result=result, error=error)


@app.route("/predict", methods=["POST"])
def predict_api():
    """REST API that accepts JSON and returns a prediction as JSON."""
    payload = request.get_json(silent=True) or {}
    data, error = parse_inputs(payload)
    if error is not None:
        logger.warning("Invalid input from API: %s", error)
        return jsonify({"error": error}), 400

    score = predict_score(**data)
    label = label_for(score)
    logger.info("API prediction: input=%s score=%s result=%s", data, score, label)
    return jsonify({"predicted_score": score, "result": label})


@app.route("/health")
def health():
    """Simple health check."""
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    # Listen on all network interfaces so Docker can map the port
    app.run(host="0.0.0.0", port=5000)