
import pandas as pd
import joblib

from pathlib import Path
from sklearn.ensemble import IsolationForest

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load processed dataset
d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

# Select sensor features
features = [
    'sensor_4',
    'sensor_7',
    'sensor_9',
    'sensor_11',
    'sensor_15'
]

X = d[features]

# Train Isolation Forest
model = IsolationForest(
    n_estimators=100,
    contamination=0.05,
    random_state=42,
    n_jobs=-1
)

print("Training Isolation Forest...")

model.fit(X)

print("Training completed!")

# Predict anomalies
predictions = model.predict(X)

# Convert predictions
# 1 = Normal
# -1 = Anomaly

d['Anomaly'] = predictions

total = len(d)
anomalies = (predictions == -1).sum()
normal = (predictions == 1).sum()

print("\nANOMALY DETECTION RESULTS")
print("-------------------------")
print("Total observations:", total)
print("Normal observations:", normal)
print("Anomalies detected:", anomalies)
print("Anomaly percentage:", round(anomalies / total * 100, 2), "%")

# Save model
model_path = PROJECT_ROOT / 'models' / 'isolation_forest_fd001.pkl'

joblib.dump(model, model_path)

# Save results
output_path = (
    PROJECT_ROOT / 'data' / 'processed'
    / 'anomaly_detection_results.csv'
)

d.to_csv(output_path, index=False)

print("\nModel saved at:", model_path)
print("Results saved at:", output_path)
