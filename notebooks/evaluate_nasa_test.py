import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load NASA test dataset
test = pd.read_csv(
    PROJECT_ROOT / 'data' / 'raw' / 'test_FD001.txt',
    sep=r'\s+',
    header=None
)

# Assign column names
test.columns = (
    ['engine_id', 'cycle']
    + [f'op_setting_{i}' for i in range(1, 4)]
    + [f'sensor_{i}' for i in range(1, 22)]
)

test = test.sort_values(
    ['engine_id', 'cycle']
).reset_index(drop=True)

# Feature engineering
for i in range(1, 22):

    sensor = f'sensor_{i}'
    grouped = test.groupby('engine_id')[sensor]

    test[f'{sensor}_rolling_mean'] = grouped.transform(
        lambda x: x.rolling(window=3).mean()
    )

    test[f'{sensor}_rolling_std'] = grouped.transform(
        lambda x: x.rolling(window=3).std()
    )

    test[f'{sensor}_trend'] = grouped.diff()

# Keep only the final observation of each engine
final_rows = test.groupby('engine_id').tail(1).copy()

# Load processed training data to get the exact feature order
train = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

feature_columns = train.drop(
    columns=['RUL', 'engine_id']
).columns

X_test = final_rows[feature_columns]

# Load actual RUL labels supplied by NASA
actual_rul = pd.read_csv(
    PROJECT_ROOT / 'data' / 'raw' / 'RUL_FD001.txt',
    sep=r'\s+',
    header=None,
    names=['RUL']
)

y_test = actual_rul['RUL'].values

# Load trained Random Forest model
model = joblib.load(
    PROJECT_ROOT / 'models' / 'random_forest_fd001.pkl'
)

# Predict
predictions = model.predict(X_test)

# Evaluate
mae = mean_absolute_error(y_test, predictions)
rmse = np.sqrt(mean_squared_error(y_test, predictions))

errors = predictions - y_test

score = np.where(
    errors < 0,
    np.exp(-errors / 13) - 1,
    np.exp(errors / 10) - 1
)

nasa_score = np.sum(score)

print("\nNASA TEST DATA EVALUATION")
print("-------------------------")
print("Test engines:", len(X_test))
print("MAE:", round(mae, 2))
print("RMSE:", round(rmse, 2))
print("NASA Score:", round(nasa_score, 2))

results = pd.DataFrame({
    'Engine_ID': final_rows['engine_id'].values,
    'Actual_RUL': y_test,
    'Predicted_RUL': np.round(predictions, 2)
})

print("\nFIRST 15 PREDICTIONS")
print(results.head(15).to_string(index=False))