
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error

PROJECT_ROOT = Path(__file__).resolve().parents[1]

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
test = test.sort_values(['engine_id', 'cycle']).reset_index(drop=True)

# Feature engineering (same as training)
sensor_cols = [f'sensor_{i}' for i in range(1, 22)]

for sensor in sensor_cols:
    test[f'{sensor}_rolling_mean'] = (
        test.groupby('engine_id')[sensor]
        .transform(lambda x: x.rolling(3).mean())
    )

    test[f'{sensor}_rolling_std'] = (
        test.groupby('engine_id')[sensor]
        .transform(lambda x: x.rolling(3).std())
    )

    test[f'{sensor}_trend'] = (
        test.groupby('engine_id')[sensor].diff()
    )

# Keep final observation of each engine
test = test.dropna()
test = test.groupby('engine_id').tail(1).reset_index(drop=True)

# Load training feature structure
train = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv',
    nrows=1
)

all_features = [
    col for col in train.columns
    if col not in ['RUL', 'engine_id']
]

features_without_cycle = [
    col for col in all_features if col != 'cycle'
]

X_with_cycle = test[all_features]
X_without_cycle = test[features_without_cycle]

# Load actual RUL labels
actual_rul = pd.read_csv(
    PROJECT_ROOT / 'data' / 'raw' / 'RUL_FD001.txt',
    sep=r'\s+',
    header=None
)[0].values

# Load both trained models
model_with_cycle = joblib.load(
    PROJECT_ROOT / 'models' / 'random_forest_fd001.pkl'
)

model_without_cycle = joblib.load(
    PROJECT_ROOT / 'models' / 'random_forest_no_cycle_fd001.pkl'
)

# Generate predictions
pred_with_cycle = model_with_cycle.predict(X_with_cycle)
pred_without_cycle = model_without_cycle.predict(X_without_cycle)

# Evaluation function
def evaluate(actual, predicted):
    mae = mean_absolute_error(actual, predicted)
    rmse = np.sqrt(mean_squared_error(actual, predicted))

    errors = predicted - actual

    nasa_penalty = np.where(
        errors < 0,
        np.exp(-errors / 13) - 1,
        np.exp(errors / 10) - 1
    )

    nasa_score = np.sum(nasa_penalty)

    return mae, rmse, nasa_score

# Compare results
results = []

for name, predictions in [
    ('Random Forest WITH cycle', pred_with_cycle),
    ('Random Forest WITHOUT cycle', pred_without_cycle)
]:
    mae, rmse, nasa_score = evaluate(actual_rul, predictions)

    results.append({
        'Model': name,
        'MAE': round(mae, 2),
        'RMSE': round(rmse, 2),
        'NASA Score': round(nasa_score, 2)
    })

print("\nMODEL COMPARISON ON NASA TEST DATA")
print("----------------------------------")

print(pd.DataFrame(results).to_string(index=False))

# Save both sets of predictions
comparison = pd.DataFrame({
    'Engine_ID': test['engine_id'].values,
    'Actual_RUL': actual_rul,
    'Predicted_With_Cycle': np.round(pred_with_cycle, 2),
    'Predicted_Without_Cycle': np.round(pred_without_cycle, 2)
})

comparison.to_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'rf_test_model_comparison.csv',
    index=False
)

print("\nFirst 15 engine predictions:")
print(comparison.head(15).to_string(index=False))

print("\nComparison saved successfully!")
