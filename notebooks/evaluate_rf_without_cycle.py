
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error

PROJECT_ROOT = Path(__file__).resolve().parents[1]

d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

X = d.drop(columns=['RUL', 'engine_id', 'cycle'])
y = d['RUL']

# Recreate the same validation split
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42
)

train_idx, val_idx = next(
    splitter.split(X, y, groups=d['engine_id'])
)

X_val = X.iloc[val_idx]
y_val = y.iloc[val_idx]

# Load second model
model = joblib.load(
    PROJECT_ROOT / 'models' / 'random_forest_no_cycle_fd001.pkl'
)

# Predict
predictions = model.predict(X_val)

# Calculate metrics
mae = mean_absolute_error(y_val, predictions)
rmse = np.sqrt(mean_squared_error(y_val, predictions))

errors = predictions - y_val.values

score = np.where(
    errors < 0,
    np.exp(-errors / 13) - 1,
    np.exp(errors / 10) - 1
)

nasa_score = np.sum(score)

print("\nRANDOM FOREST WITHOUT CYCLE")
print("---------------------------")
print(f"MAE: {mae:.2f} cycles")
print(f"RMSE: {rmse:.2f} cycles")
print(f"NASA Score: {nasa_score:.2f}")
