
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error
from xgboost import XGBRegressor

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed"
MODEL_DIR = PROJECT_ROOT / "models"

# 1. Load feature datasets
train = pd.read_csv(DATA_DIR / "train_FD002_features.csv")
val = pd.read_csv(DATA_DIR / "validation_FD002_features.csv")

# 2. Prepare features and target
excluded_columns = ["engine_id", "operating_condition", "RUL"]

feature_columns = [
    col for col in train.columns
    if col not in excluded_columns
]

X_train = train[feature_columns]
y_train = train["RUL"]

X_val = val[feature_columns]
y_val = val["RUL"]

print("\nFD002 MODEL TRAINING")
print("--------------------")
print("Training shape:", X_train.shape)
print("Validation shape:", X_val.shape)
print("Training engines:", train["engine_id"].nunique())
print("Validation engines:", val["engine_id"].nunique())

# 3. Define models
models = {
    "Linear Regression": Pipeline([
        ("scaler", StandardScaler()),
        ("model", LinearRegression())
    ]),

    "Random Forest": RandomForestRegressor(
        n_estimators=200,
        random_state=42,
        n_jobs=-1
    ),

    "XGBoost": XGBRegressor(
        n_estimators=300,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        objective="reg:squarederror",
        random_state=42,
        n_jobs=-1
    )
}

results = []

# 4. Train and evaluate
for name, model in models.items():

    print(f"\nTraining {name}...")

    model.fit(X_train, y_train)

    predictions = model.predict(X_val)

    mae = mean_absolute_error(y_val, predictions)
    rmse = np.sqrt(mean_squared_error(y_val, predictions))

    errors = predictions - y_val.to_numpy()

    nasa_penalties = np.where(
        errors < 0,
        np.exp(-errors / 13) - 1,
        np.exp(errors / 10) - 1
    )

    nasa_score = np.sum(nasa_penalties)

    results.append({
        "Model": name,
        "MAE": mae,
        "RMSE": rmse,
        "NASA_Score": nasa_score
    })

    # Save trained model
    filename = name.lower().replace(" ", "_")
    joblib.dump(model, MODEL_DIR / f"{filename}_fd002.pkl")

    print("MAE:", round(mae, 2))
    print("RMSE:", round(rmse, 2))
    print("NASA Score:", round(nasa_score, 2))

# 5. Compare models
results_df = pd.DataFrame(results).sort_values("MAE")

print("\nFD002 MODEL COMPARISON")
print("----------------------")
print(results_df.round(2).to_string(index=False))

results_df.to_csv(
    DATA_DIR / "fd002_model_comparison.csv",
    index=False
)

print("\nModels and comparison results saved!")
