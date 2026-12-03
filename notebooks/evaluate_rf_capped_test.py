
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load NASA test predictions input
test = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'nasa_test_predictions.csv'
)

# Reconstruct test features
columns = (
    ['engine_id', 'cycle']
    + [f'op_setting_{i}' for i in range(1, 4)]
    + [f'sensor_{i}' for i in range(1, 22)]
)

raw_test = pd.read_csv(
    PROJECT_ROOT / 'data' / 'raw' / 'test_FD001.txt',
    sep=r'\s+',
    header=None
)

raw_test.columns = columns
raw_test = raw_test.sort_values(
    ['engine_id', 'cycle']
).reset_index(drop=True)

sensor_cols = [f'sensor_{i}' for i in range(1, 22)]

for sensor in sensor_cols:
    raw_test[f'{sensor}_rolling_mean'] = (
        raw_test.groupby('engine_id')[sensor]
        .transform(lambda x: x.rolling(3).mean())
    )

    raw_test[f'{sensor}_rolling_std'] = (
        raw_test.groupby('engine_id')[sensor]
        .transform(lambda x: x.rolling(3).std())
    )

    raw_test[f'{sensor}_trend'] = (
        raw_test.groupby('engine_id')[sensor].diff()
    )

raw_test = raw_test.dropna()

test_features = raw_test.groupby('engine_id').tail(1)
test_features = test_features.sort_values('engine_id')

# Use exact feature order from training
train_columns = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv',
    nrows=1
).columns

feature_columns = [
    col for col in train_columns
    if col not in ['RUL', 'engine_id']
]

X_test = test_features[feature_columns]

# Original, uncapped actual RUL
actual_rul = pd.read_csv(
    PROJECT_ROOT / 'data' / 'raw' / 'RUL_FD001.txt',
    sep=r'\s+',
    header=None
)[0].values

# Load capped model
model = joblib.load(
    PROJECT_ROOT / 'models' / 'random_forest_capped_fd001.pkl'
)

predictions = model.predict(X_test)

# Evaluation
mae = mean_absolute_error(actual_rul, predictions)
rmse = np.sqrt(mean_squared_error(actual_rul, predictions))

errors = predictions - actual_rul

penalties = np.where(
    errors < 0,
    np.exp(-errors / 13) - 1,
    np.exp(errors / 10) - 1
)

nasa_score = np.sum(penalties)

print("\nCAPPED RANDOM FOREST - NASA TEST RESULTS")
print("----------------------------------------")
print("MAE:", round(mae, 2))
print("RMSE:", round(rmse, 2))
print("NASA Score:", round(nasa_score, 2))

results = pd.DataFrame({
    'Engine_ID': test_features['engine_id'].values,
    'Actual_RUL': actual_rul,
    'Predicted_RUL': np.round(predictions, 2)
})

results.to_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'capped_rf_test_predictions.csv',
    index=False
)

print("\nFirst 15 predictions:")
print(results.head(15).to_string(index=False))
