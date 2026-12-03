
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.model_selection import GroupShuffleSplit
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load processed dataset
d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

X = d.drop(columns=['RUL', 'engine_id'])
y = d['RUL']

# Recreate the same engine-wise split
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42
)

train_idx, val_idx = next(
    splitter.split(X, y, groups=d['engine_id'])
)

X_train = X.iloc[train_idx]
y_train = y.iloc[train_idx]

X_val = X.iloc[val_idx]
y_val = y.iloc[val_idx]

# Load capped Random Forest model
model = joblib.load(
    PROJECT_ROOT / 'models' / 'random_forest_capped_fd001.pkl'
)

# Calculate baseline performance
predictions = model.predict(X_val)

baseline_mae = mean_absolute_error(
    y_val,
    predictions
)

print("BASELINE MAE:", round(baseline_mae, 2))

# Calculate permutation importance
result = permutation_importance(
    model,
    X_val,
    y_val,
    scoring='neg_mean_absolute_error',
    n_repeats=5,
    random_state=42,
    n_jobs=-1
)

importance = pd.DataFrame({
    'Feature': X_val.columns,
    'Importance': result.importances_mean,
    'Std': result.importances_std
})

importance = importance.sort_values(
    by='Importance',
    ascending=False
)

print("\nTOP 15 PERMUTATION FEATURES")
print("---------------------------")

print(
    importance.head(15).to_string(index=False)
)

# Save results
output_path = (
    PROJECT_ROOT / 'data' / 'processed'
    / 'permutation_importance.csv'
)

importance.to_csv(output_path, index=False)

print("\nResults saved at:", output_path)
