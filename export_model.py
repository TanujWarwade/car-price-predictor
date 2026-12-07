import json
import os

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "Cleaned Car.csv")
OUT_PATH = os.path.join(BASE_DIR, "model_data.json")


def export():
    df = pd.read_csv(DATA_PATH)
    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])

    # Exclude extreme typo outlier (85L Mahindra XUV500)
    df_train = df[df["Price"] < 6_000_000].copy()

    features = ["name", "company", "year", "kms_driven", "fuel_type"]
    X = df_train[features]
    y_log = np.log1p(df_train["Price"].to_numpy())

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), ["name", "company", "fuel_type"]),
            ("num", StandardScaler(), ["year", "kms_driven"]),
        ]
    )
    model = Pipeline([("preprocessor", preprocessor), ("regressor", Ridge(alpha=0.5))])
    model.fit(X, y_log)

    pre = model.named_steps["preprocessor"]
    ohe = pre.named_transformers_["cat"]
    scaler = pre.named_transformers_["num"]
    reg = model.named_steps["regressor"]

    name_cats = ohe.categories_[0].tolist()
    company_cats = ohe.categories_[1].tolist()
    fuel_cats = ohe.categories_[2].tolist()

    n_name = len(name_cats)
    n_comp = len(company_cats)
    n_fuel = len(fuel_cats)

    coef = reg.coef_.tolist()
    name_weights = dict(zip(name_cats, coef[:n_name]))
    company_weights = dict(zip(company_cats, coef[n_name : n_name + n_comp]))
    fuel_weights = dict(zip(fuel_cats, coef[n_name + n_comp : n_name + n_comp + n_fuel]))

    year_coef, kms_coef = coef[-2], coef[-1]
    year_mean, kms_mean = scaler.mean_.tolist()
    year_scale, kms_scale = scaler.scale_.tolist()

    companies = sorted(df["company"].dropna().unique().tolist())
    fuel_types = sorted(df["fuel_type"].dropna().unique().tolist())
    company_models = {
        c: sorted(g["name"].dropna().unique().tolist())
        for c, g in df.groupby("company")
    }

    payload = {
        "companies": companies,
        "fuel_types": fuel_types,
        "company_models": company_models,
        "year_min": int(df["year"].min()),
        "year_max": int(df["year"].max()),
        "intercept": float(reg.intercept_),
        "name_weights": name_weights,
        "company_weights": company_weights,
        "fuel_weights": fuel_weights,
        "year_coef": float(year_coef),
        "kms_coef": float(kms_coef),
        "year_mean": float(year_mean),
        "kms_mean": float(kms_mean),
        "year_scale": float(year_scale),
        "kms_scale": float(kms_scale),
    }

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f)

    print(f"Exported {OUT_PATH} ({os.path.getsize(OUT_PATH)} bytes)")


if __name__ == "__main__":
    export()
