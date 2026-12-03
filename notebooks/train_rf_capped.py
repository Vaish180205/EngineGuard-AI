
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import RandomForestRegressor

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load processed training data
d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

# Separate features and original RUL
X = d.drop(columns=['RUL', 'engine_id'])
y = d['RUL']

# Cap RUL at 125
y_capped = y.clip(upper=125)

print("Original maximum RUL:", y.max())
print("Capped maximum RUL:", y_capped.max())

# Same engine-wise train-validation split
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42
)

train_idx, val_idx = next(
    splitter.split(X, y_capped, groups=d['engine_id'])
)

X_train = X.iloc[train_idx]
y_train = y_capped.iloc[train_idx]

X_val = X.iloc[val_idx]
y_val = y_capped.iloc[val_idx]

# Train Random Forest
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

print("\nTraining Random Forest with capped RUL...")

model.fit(X_train, y_train)

print("Training completed!")

# Save model
model_path = PROJECT_ROOT / 'models' / 'random_forest_capped_fd001.pkl'

joblib.dump(model, model_path)

print("Model saved at:", model_path)
print("Training observations:", len(X_train))
print("Validation observations:", len(X_val))
print("Number of features:", X_train.shape[1])
