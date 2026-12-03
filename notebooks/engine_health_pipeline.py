
import pandas as pd
import numpy as np
import joblib

from pathlib import Path

# Project location
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load processed training data to get exact feature order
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
d = d.sort_values(['engine_id', 'cycle']).copy()

# Feature engineering (same as training)
for i in range(1, 22):
    col = f'sensor_{i}'
    grouped = d.groupby('engine_id')[col]

    d[f'{col}_rolling_mean'] = grouped.transform(
        lambda x: x.rolling(3).mean()
    )

    d[f'{col}_rolling_std'] = grouped.transform(
        lambda x: x.rolling(3).std()
    )

    d[f'{col}_trend'] = grouped.diff()

# Remove incomplete rolling windows
d = d.dropna().copy()

# Select the latest observation of every engine
latest = d.groupby('engine_id').tail(1).copy()

# Prepare inputs for both models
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

# RUL predictions
latest['Predicted_RUL'] = rul_model.predict(X_rul)

# Anomaly predictions and scores
latest['Anomaly'] = anomaly_model.predict(X_anomaly)

latest['Anomaly_Score'] = (
    anomaly_model.decision_function(X_anomaly)
)

# Convert anomaly labels into readable status
latest['Anomaly_Status'] = np.where(
    latest['Anomaly'] == -1,
    'Unusual',
    'Normal'
)

# Prepare final results
results = latest[
    [
        'engine_id',
        'cycle',
        'Predicted_RUL',
        'Anomaly_Status',
        'Anomaly_Score'
    ]
].copy()

results['Predicted_RUL'] = results['Predicted_RUL'].round(2)
results['Anomaly_Score'] = results['Anomaly_Score'].round(5)

print("\nENGINEGUARD AI - ENGINE HEALTH RESULTS")
print("--------------------------------------")

print(results.head(15).to_string(index=False))

print("\nTOTAL ENGINES:", len(results))

print(
    "Engines with unusual readings:",
    (results['Anomaly_Status'] == 'Unusual').sum()
)

# Save combined results
output_path = (
    PROJECT_ROOT / 'data' / 'processed' /
    'engine_health_results.csv'
)

results.to_csv(output_path, index=False)

print("\nResults saved at:", output_path)
