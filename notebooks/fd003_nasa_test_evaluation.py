
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
MODEL_DIR = PROJECT_ROOT / "models"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# 1. Dataset columns
columns = (
    ["engine_id", "cycle"]
    + [f"op_setting_{i}" for i in range(1, 4)]
    + [f"sensor_{i}" for i in range(1, 22)]
)

sensors = [f"sensor_{i}" for i in range(1, 22)]

# 2. Load FD003 datasets
train = pd.read_csv(
    RAW_DIR / "train_FD003.txt",
    sep=r"\s+",
    header=None
)
train.columns = columns

test = pd.read_csv(
    RAW_DIR / "test_FD003.txt",
    sep=r"\s+",
    header=None
)
test.columns = columns

actual_rul = pd.read_csv(
    RAW_DIR / "RUL_FD003.txt",
    sep=r"\s+",
    header=None
).iloc[:, 0].to_numpy()

train = train.sort_values(
    ["engine_id", "cycle"]
).reset_index(drop=True)

test = test.sort_values(
    ["engine_id", "cycle"]
).reset_index(drop=True)

print("\nFD003 NASA TEST EVALUATION")
print("--------------------------")
print("Training observations:", len(train))
print("Training engines:", train["engine_id"].nunique())
print("Test observations:", len(test))
print("Test engines:", test["engine_id"].nunique())
print("RUL labels:", len(actual_rul))

# 3. Feature engineering
def create_features(data):

    data = data.sort_values(
        ["engine_id", "cycle"]
    ).copy()

    for sensor in sensors:

        grouped = data.groupby("engine_id")[sensor]

        data[f"{sensor}_rolling_mean"] = grouped.transform(
            lambda x: x.rolling(window=3).mean()
        )

        data[f"{sensor}_rolling_std"] = grouped.transform(
            lambda x: x.rolling(window=3).std()
        )

        data[f"{sensor}_trend"] = grouped.diff()

    return data.dropna().copy()


train_features = create_features(train)
test_features = create_features(test)

# 4. Generate training RUL
max_cycles = train.groupby("engine_id")["cycle"].max()

train_features["RUL"] = (
    train_features["engine_id"].map(max_cycles)
    - train_features["cycle"]
)

# 5. Select features
feature_columns = (
    sensors
    + [f"{s}_rolling_mean" for s in sensors]
    + [f"{s}_rolling_std" for s in sensors]
    + [f"{s}_trend" for s in sensors]
    + ["cycle", "op_setting_1", "op_setting_2", "op_setting_3"]
)

X_train = train_features[feature_columns]
y_train = train_features["RUL"]

# 6. Train Random Forest
print("\nTraining FD003 Random Forest...")

model = RandomForestRegressor(
    n_estimators=80,
    max_depth=18,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

print("Training completed!")
print("Feature count:", len(feature_columns))

# 7. Select final observation per test engine
final_test = (
    test_features.sort_values(["engine_id", "cycle"])
    .groupby("engine_id")
    .tail(1)
    .sort_values("engine_id")
    .reset_index(drop=True)
)

X_test = final_test[feature_columns]

# 8. Predict
predictions = model.predict(X_test)

if len(predictions) != len(actual_rul):
    raise ValueError("Prediction and RUL label counts do not match!")

errors = predictions - actual_rul

# 9. Evaluate
mae = mean_absolute_error(actual_rul, predictions)

rmse = np.sqrt(
    mean_squared_error(actual_rul, predictions)
)

nasa_score = np.sum(
    np.where(
        errors < 0,
        np.exp(-errors / 13) - 1,
        np.exp(errors / 10) - 1
    )
)

print("\nFD003 NASA TEST RESULTS")
print("-----------------------")
print("Test engines:", len(predictions))
print("MAE:", round(mae, 2))
print("RMSE:", round(rmse, 2))
print("NASA Score:", round(nasa_score, 2))

# 10. Save predictions
results = pd.DataFrame({
    "engine_id": final_test["engine_id"],
    "actual_RUL": actual_rul,
    "predicted_RUL": predictions,
    "error": errors
})

results.to_csv(
    PROCESSED_DIR / "fd003_nasa_test_predictions.csv",
    index=False
)

# 11. Save model
joblib.dump(
    model,
    MODEL_DIR / "random_forest_fd003_final.pkl"
)

print("\nFirst 10 predictions:")
print(results.head(10).round(2).to_string(index=False))

print("\nFD003 model and predictions saved successfully!")
