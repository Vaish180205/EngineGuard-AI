
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load training data to get the exact feature order
train = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

all_features = [
    c for c in train.columns
    if c not in ['RUL', 'engine_id']
]

no_cycle_features = [
    c for c in all_features if c != 'cycle'
]

# Load NASA test data
columns = (
    ['engine_id', 'cycle']
    + [f'op_setting_{i}' for i in range(1, 4)]
    + [f'sensor_{i}' for i in range(1, 22)]
)

test = pd.read_csv(
    PROJECT_ROOT / 'data' / 'raw' / 'test_FD001.txt',
    sep=r'\s+',
    header=None
)

test.columns = columns
test = test.sort_values(['engine_id', 'cycle']).copy()

# Recreate the same engineered features
for i in range(1, 22):
    col = f'sensor_{i}'
    grouped = test.groupby('engine_id')[col]

    test[f'{col}_rolling_mean'] = grouped.transform(
        lambda x: x.rolling(3).mean()
    )

    test[f'{col}_rolling_std'] = grouped.transform(
        lambda x: x.rolling(3).std()
    )

    test[f'{col}_trend'] = grouped.diff()

# Remove incomplete initial windows
test = test.dropna().copy()

# Take the final observation of each engine
final_rows = test.groupby('engine_id').tail(1).copy()

# Prepare feature matrices
X_full = final_rows[all_features]
X_no_cycle = final_rows[no_cycle_features]

# Actual RUL labels
actual = pd.read_csv(
    PROJECT_ROOT / 'data' / 'raw' / 'RUL_FD001.txt',
    sep=r'\s+',
    header=None
)[0].values

# Load trained models
models = {
    'Random Forest': (
        'random_forest_fd001.pkl', X_full
    ),
    'Random Forest without cycle': (
        'random_forest_no_cycle_fd001.pkl', X_no_cycle
    ),
    'Linear Regression': (
        'linear_regression_fd001.pkl', X_no_cycle
    ),
    'XGBoost': (
        'xgboost_no_cycle_fd001.pkl', X_no_cycle
    ),
    'Capped Random Forest': (
        'random_forest_capped_fd001.pkl', X_full
    )
}

results = []

for name, (filename, X) in models.items():

    model = joblib.load(
        PROJECT_ROOT / 'models' / filename
    )

    predictions = model.predict(X)

    errors = predictions - actual

    mae = mean_absolute_error(actual, predictions)
    rmse = np.sqrt(mean_squared_error(actual, predictions))

    score = np.where(
        errors < 0,
        np.exp(-errors / 13) - 1,
        np.exp(errors / 10) - 1
    ).sum()

    results.append({
        'Model': name,
        'MAE': mae,
        'RMSE': rmse,
        'NASA_Score': score
    })

comparison = pd.DataFrame(results)

print("\nFINAL MODEL COMPARISON - NASA TEST DATA")
print("---------------------------------------")
print(comparison.round(2).to_string(index=False))

output_path = (
    PROJECT_ROOT / 'data' / 'processed' /
    'final_model_comparison.csv'
)

comparison.to_csv(output_path, index=False)

print("\nResults saved at:", output_path)
