
import pandas as pd
import joblib
import numpy as np

from pathlib import Path
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load dataset
d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

X = d.drop(columns=['RUL', 'engine_id'])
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

# Load model and predict
model = joblib.load(
    PROJECT_ROOT / 'models' / 'random_forest_fd001.pkl'
)

predictions = model.predict(X_val)

# Calculate MAE and RMSE
mae = mean_absolute_error(y_val, predictions)

rmse = np.sqrt(
    mean_squared_error(y_val, predictions)
)

# Calculate NASA asymmetric score
errors = predictions - y_val.values

score = np.where(
    errors < 0,
    np.exp(-errors / 13) - 1,
    np.exp(errors / 10) - 1
)

nasa_score = np.sum(score)

print("\nMODEL EVALUATION RESULTS")
print("------------------------")
print("MAE:", round(mae, 2), "cycles")
print("RMSE:", round(rmse, 2), "cycles")
print("NASA Score:", round(nasa_score, 2))
