
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import GroupShuffleSplit

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load processed dataset
d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

# Separate features and target
X = d.drop(columns=['RUL', 'engine_id'])
y = d['RUL']

# Recreate the same train-validation split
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

# Load trained model
model = joblib.load(
    PROJECT_ROOT / 'models' / 'random_forest_fd001.pkl'
)

# Predict RUL
predictions = model.predict(X_val)

# Compare actual and predicted RUL
results = pd.DataFrame({
    'Actual_RUL': y_val.values,
    'Predicted_RUL': predictions
})

print("\nFirst 15 predictions:")
print(results.head(15).round(2).to_string(index=False))

print("\nTotal predictions:", len(predictions))
