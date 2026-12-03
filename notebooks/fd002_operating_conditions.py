
import pandas as pd
from pathlib import Path
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

PROJECT_ROOT = Path(__file__).resolve().parents[1]

columns = (
    ['engine_id', 'cycle']
    + [f'op_setting_{i}' for i in range(1, 4)]
    + [f'sensor_{i}' for i in range(1, 22)]
)

d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'raw' / 'train_FD002.txt',
    sep=r'\s+',
    header=None
)

d.columns = columns

# Select operating settings
settings = [
    'op_setting_1',
    'op_setting_2',
    'op_setting_3'
]

X = d[settings]

# Standardise operating settings
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Identify six operating conditions
kmeans = KMeans(
    n_clusters=6,
    random_state=42,
    n_init=10
)

d['operating_condition'] = kmeans.fit_predict(X_scaled)

# Display results
print("\nFD002 OPERATING CONDITION ANALYSIS")
print("----------------------------------")

print("Number of conditions:", d['operating_condition'].nunique())

print("\nObservations per condition:")
print(d['operating_condition'].value_counts().sort_index())

print("\nAverage operating settings per condition:")
print(
    d.groupby('operating_condition')[settings]
    .mean()
    .round(3)
)

# Save condition-labelled dataset
output_path = (
    PROJECT_ROOT / 'data' / 'processed' /
    'train_FD002_conditions.csv'
)

d.to_csv(output_path, index=False)

print("\nSaved at:", output_path)
