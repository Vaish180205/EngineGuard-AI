
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import IsolationForest

PROJECT_ROOT = Path(__file__).resolve().parents[1]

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

# Split by engine, not by individual observations
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42
)

train_idx, test_idx = next(
    splitter.split(d, groups=d['engine_id'])
)

train_data = d.iloc[train_idx].copy()
test_data = d.iloc[test_idx].copy()

# Use only early-life observations from training engines
healthy_train = train_data[train_data['RUL'] > 125]

X_healthy = healthy_train[features]

print("Training engines:", train_data['engine_id'].nunique())
print("Unseen test engines:", test_data['engine_id'].nunique())
print("Healthy baseline observations:", len(X_healthy))

# Train anomaly detector
model = IsolationForest(
    n_estimators=100,
    contamination='auto',
    random_state=42,
    n_jobs=-1
)

model.fit(X_healthy)

# Evaluate on unseen engines
test_data['Anomaly'] = model.predict(test_data[features])

# Group by RUL
bins = [-1, 25, 50, 100, float('inf')]
labels = ['0-25', '26-50', '51-100', 'Above 100']

test_data['RUL_Group'] = pd.cut(
    test_data['RUL'],
    bins=bins,
    labels=labels
)

results = test_data.groupby(
    'RUL_Group',
    observed=False
).agg(
    Total_Observations=('Anomaly', 'count'),
    Anomalies=('Anomaly', lambda x: (x == -1).sum())
)

results['Anomaly_Percentage'] = (
    results['Anomalies'] /
    results['Total_Observations'] * 100
)

print("\nUNSEEN ENGINE ANOMALY RESULTS")
print("--------------------------------")
print(results.round(2))

# Save model and evaluation results
joblib.dump(
    model,
    PROJECT_ROOT / 'models' / 'validated_healthy_baseline.pkl'
)

test_data.to_csv(
    PROJECT_ROOT / 'data' / 'processed' /
    'healthy_baseline_validation.csv',
    index=False
)

print("\nModel and validation results saved!")
