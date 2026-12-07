import json
import math
import os

from flask import Flask, jsonify, render_template, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DATA_PATH = os.path.join(BASE_DIR, "model_data.json")

app = Flask(__name__)

with open(MODEL_DATA_PATH, "r", encoding="utf-8") as f:
    MODEL_DATA = json.load(f)

COMPANIES = MODEL_DATA["companies"]
FUEL_TYPES = MODEL_DATA["fuel_types"]
COMPANY_MODELS = MODEL_DATA["company_models"]
YEAR_MIN = MODEL_DATA["year_min"]
YEAR_MAX = MODEL_DATA["year_max"]


def predict_price(name: str, company: str, year: int, kms_driven: int, fuel_type: str) -> int:
    """Compute exact log-price Ridge prediction using exported weights."""
    log_price = (
        MODEL_DATA["intercept"]
        + MODEL_DATA["name_weights"].get(name, 0.0)
        + MODEL_DATA["company_weights"].get(company, 0.0)
        + MODEL_DATA["fuel_weights"].get(fuel_type, 0.0)
        + MODEL_DATA["year_coef"] * ((year - MODEL_DATA["year_mean"]) / MODEL_DATA["year_scale"])
        + MODEL_DATA["kms_coef"] * ((kms_driven - MODEL_DATA["kms_mean"]) / MODEL_DATA["kms_scale"])
    )
    return max(20000, int(round(math.expm1(log_price))))


def format_inr(amount: float) -> str:
    n = int(round(amount))
    s = str(abs(n))
    if len(s) <= 3:
        formatted = s
    else:
        last3 = s[-3:]
        rest = s[:-3]
        parts = []
        while len(rest) > 2:
            parts.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            parts.append(rest)
        formatted = ",".join(reversed(parts)) + "," + last3
    return f"{'-' if n < 0 else ''}₹{formatted}"


def format_lakh(amount: float) -> str:
    if amount >= 1e7:
        return f"₹{amount / 1e7:.2f} Cr"
    if amount >= 1e5:
        return f"₹{amount / 1e5:.2f} Lakh"
    return format_inr(amount)


@app.route("/", methods=["GET", "POST"])
def index():
    predicted_price = None
    formatted_price = None
    formatted_lakh = None

    if request.method == "POST":
        company = str(request.form.get("company", "")).strip()
        name = str(request.form.get("name", "")).strip()
        fuel_type = str(request.form.get("fuel_type", "")).strip()
        try:
            year = int(request.form.get("year", 2015))
            kms_driven = int(request.form.get("kms_driven", 35000))
        except (TypeError, ValueError):
            year, kms_driven = 2015, 35000

        if company in COMPANY_MODELS and name in COMPANY_MODELS[company] and fuel_type in FUEL_TYPES:
            predicted_price = predict_price(name, company, year, kms_driven, fuel_type)
            formatted_price = format_inr(predicted_price)
            formatted_lakh = format_lakh(predicted_price)

    return render_template(
        "index.html",
        companies=COMPANIES,
        fuel_types=FUEL_TYPES,
        company_models=COMPANY_MODELS,
        year_min=YEAR_MIN,
        year_max=YEAR_MAX,
        predicted_price=predicted_price,
        formatted_price=formatted_price,
        formatted_lakh=formatted_lakh,
    )


@app.route("/api/predict", methods=["POST"])
def api_predict():
    payload = request.get_json(silent=True) or {}

    company = str(payload.get("company", "")).strip()
    name = str(payload.get("name", "")).strip()
    fuel_type = str(payload.get("fuel_type", "")).strip()

    try:
        year = int(payload.get("year", 2015))
        kms_driven = int(payload.get("kms_driven", 35000))
    except (TypeError, ValueError):
        return jsonify({"error": "Please enter valid numbers for year and kilometers."}), 400

    if not company or company not in COMPANY_MODELS:
        return jsonify({"error": "Please select a valid car brand."}), 400
    if not name or name not in COMPANY_MODELS[company]:
        return jsonify({"error": "Please select a valid car model."}), 400
    if not fuel_type or fuel_type not in FUEL_TYPES:
        return jsonify({"error": "Please select a valid fuel type."}), 400
    if year < 1990 or year > 2026:
        return jsonify({"error": "Year must be between 1990 and 2026."}), 400
    if kms_driven < 0 or kms_driven > 1_000_000:
        return jsonify({"error": "Kilometers driven must be between 0 and 1,000,000."}), 400

    predicted_price = predict_price(name, company, year, kms_driven, fuel_type)

    return jsonify(
        {
            "predicted_price": predicted_price,
            "formatted_price": format_inr(predicted_price),
            "formatted_lakh": format_lakh(predicted_price),
        }
    )


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5000)
