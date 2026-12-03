
import pandas as pd
import joblib

from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load processed dataset
d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

# Select the same five sensors
features = [
    'sensor_4',
    'sensor_7',
    'sensor_9',
    'sensor_11',
    'sensor_15'
]

X = d[features]

# Standardise sensor readings
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

print("Original sensor readings:")
print(X.describe().round(2))

print("\nStandardised sensor readings:")
print(
    pd.DataFrame(X_scaled, columns=features)
    .describe()
    .round(2)
)

# Train Isolation Forest
model = IsolationForest(
    n_estimators=100,
    contamination=0.05,
    random_state=42,
    n_jobs=-1
)

print("\nTraining scaled Isolation Forest...")

model.fit(X_scaled)

print("Training completed!")

# Predict anomalies
predictions = model.predict(X_scaled)

d['Anomaly_Scaled'] = predictions

total = len(d)
anomalies = (predictions == -1).sum()
normal = (predictions == 1).sum()

print("\nSCALED ANOMALY DETECTION RESULTS")
print("--------------------------------")
print("Total observations:", total)
print("Normal observations:", normal)
print("Anomalies detected:", anomalies)
print(
    "Anomaly percentage:",
    round(anomalies / total * 100, 2),
    "%"
)

# Save scaler and model
joblib.dump(
    scaler,
    PROJECT_ROOT / 'models' / 'anomaly_scaler_fd001.pkl'
)

joblib.dump(
    model,
    PROJECT_ROOT / 'models' / 'isolation_forest_scaled_fd001.pkl'
)

# Save results
output_path = (
    PROJECT_ROOT / 'data' / 'processed'
    / 'anomaly_detection_scaled_results.csv'
)

d.to_csv(output_path, index=False)

print("\nScaled model and scaler saved!")
print("Results saved at:", output_path)
