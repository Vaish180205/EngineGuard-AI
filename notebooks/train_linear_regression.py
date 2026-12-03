
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import GroupShuffleSplit
from sklearn.linear_model import LinearRegression

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load processed dataset
d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

# Remove RUL, engine_id and cycle
X = d.drop(columns=['RUL', 'engine_id', 'cycle'])
y = d['RUL']

# Same engine-wise split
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

# Train Linear Regression
model = LinearRegression()

print("Training Linear Regression...")
model.fit(X_train, y_train)

# Save model
model_path = (
    PROJECT_ROOT / 'models' / 'linear_regression_fd001.pkl'
)

joblib.dump(model, model_path)

print("Training completed!")
print("Model saved at:", model_path)
print("Training observations:", len(X_train))
print("Validation observations:", len(X_val))
print("Number of input features:", X_train.shape[1])
