
import pandas as pd
import numpy as np
import joblib

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load training data to get the exact feature order
train = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' /
    'train_FD001_features.csv'
)

model_features = [
    col for col in train.columns
    if col not in ['RUL', 'engine_id']
]

# Load NASA test data
columns = (
    ['engine_id', 'cycle']
    + [f'op_setting_{i}' for i in range(1, 4)]
    + [f'sensor_{i}' for i in range(1, 22)]
)

d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'raw' / 'test_FD001.txt',
    sep=r'\s+',
    header=None
)

d.columns = columns

# Ask user for engine ID
engine_id = int(input("Enter Engine ID (1-100): "))

if engine_id not in d['engine_id'].unique():
    raise ValueError("Invalid Engine ID!")

# Select the chosen engine
engine = d[d['engine_id'] == engine_id].copy()
engine = engine.sort_values('cycle')

# Feature engineering
for i in range(1, 22):
    col = f'sensor_{i}'

    engine[f'{col}_rolling_mean'] = (
        engine[col].rolling(3).mean()
    )

    engine[f'{col}_rolling_std'] = (
        engine[col].rolling(3).std()
    )

    engine[f'{col}_trend'] = engine[col].diff()

# Remove incomplete rolling windows
engine = engine.dropna().copy()

if engine.empty:
    raise ValueError("Not enough readings for feature engineering.")

# Select latest observation
latest = engine.tail(1)

# Prepare model inputs
X_rul = latest[model_features]

anomaly_features = [
    'sensor_4',
    'sensor_7',
    'sensor_9',
    'sensor_11',
    'sensor_15'
]

X_anomaly = latest[anomaly_features]

# Load trained models
rul_model = joblib.load(
    PROJECT_ROOT / 'models' /
    'random_forest_capped_fd001.pkl'
)

anomaly_model = joblib.load(
    PROJECT_ROOT / 'models' /
    'validated_healthy_baseline.pkl'
)

# Generate predictions
predicted_rul = rul_model.predict(X_rul)[0]

anomaly_prediction = anomaly_model.predict(X_anomaly)[0]

anomaly_score = anomaly_model.decision_function(X_anomaly)[0]

status = (
    "Unusual"
    if anomaly_prediction == -1
    else "Normal"
)

# Display results
print("\nENGINEGUARD AI - SINGLE ENGINE HEALTH REPORT")
print("---------------------------------------------")

print("Engine ID:", engine_id)
print("Latest Cycle:", int(latest['cycle'].iloc[0]))
print("Predicted RUL:", round(predicted_rul, 2), "cycles")
print("Anomaly Status:", status)
print("Anomaly Score:", round(anomaly_score, 5))

if predicted_rul >= 125:
    print("RUL Note: Prediction is at the 125-cycle cap.")

print("\nAnalysis completed!")
