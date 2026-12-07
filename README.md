# AutoValue AI — Car Price Predictor

A Flask web application powered by your trained `LinearRegressionModel.pkl` and `Cleaned Car.csv` dataset.

## Features
- **Instant ML Valuation**: Uses your exact trained `OneHotEncoder` + `LinearRegression` weights to predict resale prices in INR (`₹`) and Lakhs.
- **Cascading Brand & Model Filter**: Dynamically filters all 463 models across 25 brands with live text search.
- **Price Trajectory Chart**: Interactive SVG chart showing predicted value across neighboring manufacturing years.
- **Comparable Market Listings**: Displays the closest real cars from `Cleaned Car.csv` for side-by-side context.
- **Saved Comparisons**: Save multiple predictions to compare vehicles side-by-side.

## Running Locally

```bash
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.
