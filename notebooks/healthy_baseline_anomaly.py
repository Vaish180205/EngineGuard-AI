
import pandas as pd
import joblib

from pathlib import Path
from sklearn.ensemble import IsolationForest

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load processed dataset
d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

features = [
    'sensor_4',
    'sensor_7',
    'sensor_9',
    'sensor_11',
    'sensor_15'
]

# Select early-life observations as baseline
healthy_data = d[d['RUL'] > 125]
X_healthy = healthy_data[features]

print("Baseline observations:", len(X_healthy))

# Train only on baseline observations
model = IsolationForest(
    n_estimators=100,
    contamination='auto',
    random_state=42,
    n_jobs=-1
)

model.fit(X_healthy)

# Detect anomalies across all observations
X_all = d[features]

d['Healthy_Baseline_Anomaly'] = model.predict(X_all)
d['Healthy_Baseline_Score'] = model.decision_function(X_all)

# Compare anomaly percentages across RUL groups
bins = [-1, 25, 50, 100, float('inf')]
labels = ['0-25', '26-50', '51-100', 'Above 100']

d['RUL_Group'] = pd.cut(
    d['RUL'],
    bins=bins,
    labels=labels
)

analysis = d.groupby('RUL_Group', observed=False).agg(
    Total_Observations=('Healthy_Baseline_Anomaly', 'count'),
    Anomalies=(
        'Healthy_Baseline_Anomaly',
        lambda x: (x == -1).sum()
    )
)

analysis['Anomaly_Percentage'] = (
    analysis['Anomalies'] /
    analysis['Total_Observations'] * 100
)

print("\nHEALTHY-BASELINE ANOMALY RESULTS")
print("--------------------------------")
print(analysis.round(2))

# Save model and results
joblib.dump(
    model,
    PROJECT_ROOT / 'models' / 'healthy_baseline_isolation_forest.pkl'
)

d.to_csv(
    PROJECT_ROOT / 'data' / 'processed' /
    'healthy_baseline_anomaly_results.csv',
    index=False
)

print("\nModel and results saved successfully!")
