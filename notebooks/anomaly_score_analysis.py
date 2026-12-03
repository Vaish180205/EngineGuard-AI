
import pandas as pd
import joblib

from pathlib import Path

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

# Load trained Isolation Forest
model = joblib.load(
    PROJECT_ROOT / 'models' / 'isolation_forest_fd001.pkl'
)

# Generate anomaly classifications and scores
d['Anomaly'] = model.predict(X)
d['Anomaly_Score'] = model.decision_function(X)

# Sort from most unusual to least unusual
most_unusual = d.sort_values(
    by='Anomaly_Score',
    ascending=True
)

print("\nTOP 15 MOST UNUSUAL OBSERVATIONS")
print("--------------------------------")

print(
    most_unusual[
        ['engine_id', 'cycle', 'Anomaly', 'Anomaly_Score']
    ].head(15).to_string(index=False)
)

print("\nANOMALY SCORE SUMMARY")
print("---------------------")
print(d['Anomaly_Score'].describe())

# Save results
output_path = (
    PROJECT_ROOT / 'data' / 'processed' / 'anomaly_score_results.csv'
)

d.to_csv(output_path, index=False)

print("\nResults saved at:", output_path)
