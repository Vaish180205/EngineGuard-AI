
import pandas as pd
from pathlib import Path
from sklearn.model_selection import GroupShuffleSplit

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load processed dataset
d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

# Separate input features and target
X = d.drop(columns=['RUL', 'engine_id'])
y = d['RUL']

# Split by engine ID
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42
)

train_idx, val_idx = next(
    splitter.split(X, y, groups=d['engine_id'])
)

X_train = X.iloc[train_idx]
X_val = X.iloc[val_idx]

y_train = y.iloc[train_idx]
y_val = y.iloc[val_idx]

print("Training shape:", X_train.shape)
print("Validation shape:", X_val.shape)

print("Training engines:", d.iloc[train_idx]['engine_id'].nunique())
print("Validation engines:", d.iloc[val_idx]['engine_id'].nunique())

print(
    "Common engines:",
    set(d.iloc[train_idx]['engine_id']) &
    set(d.iloc[val_idx]['engine_id'])
)
