import pandas as pd
from pathlib import Path

# ==========================================
# 1. SET PROJECT ROOT
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]


# ==========================================
# 2. LOAD DATASET
# ==========================================

d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'raw' / 'train_FD001.txt',
    sep=r'\s+',
    header=None
)

print("Original dataset shape:", d.shape)


# ==========================================
# 3. ASSIGN COLUMN NAMES
# ==========================================

d.columns = (
    ['engine_id', 'cycle']
    + [f'op_setting_{i}' for i in range(1, 4)]
    + [f'sensor_{i}' for i in range(1, 22)]
)


# ==========================================
# 4. SORT DATA
# ==========================================

d = d.sort_values(['engine_id', 'cycle']).reset_index(drop=True)


# ==========================================
# 5. IDENTIFY SENSOR COLUMNS
# ==========================================

sensor_columns = [f'sensor_{i}' for i in range(1, 22)]


# ==========================================
# 6. GENERATE FEATURES FOR ALL SENSORS
# ==========================================

for sensor in sensor_columns:

    # Rolling mean: average of previous 3 readings
    d[f'{sensor}_rolling_mean'] = (
        d.groupby('engine_id')[sensor]
         .transform(lambda x: x.rolling(window=3).mean())
    )

    # Rolling standard deviation: variation in previous 3 readings
    d[f'{sensor}_rolling_std'] = (
        d.groupby('engine_id')[sensor]
         .transform(lambda x: x.rolling(window=3).std())
    )

    # Trend: difference between current and previous reading
    d[f'{sensor}_trend'] = (
        d.groupby('engine_id')[sensor].diff()
    )


# ==========================================
# 7. DISPLAY ENGINEERED FEATURES
# ==========================================

print("\nTotal columns:", len(d.columns))

print("\nNew features:")
print(d.columns[26:].tolist())


# ==========================================
# 8. DISPLAY SAMPLE FEATURES
# ==========================================

print("\nSample features for Engine 1:")

print(
    d[['engine_id', 'cycle', 'sensor_2',
       'sensor_2_rolling_mean',
       'sensor_2_rolling_std',
       'sensor_2_trend']].head(10)
)


# ==========================================
# 9. CHECK MISSING VALUES
# ==========================================

feature_columns = d.columns[26:]

print("\nMissing values in engineered features:")
print(d[feature_columns].isnull().sum().head(15))


# ==========================================
# 10. REMOVE INCOMPLETE INITIAL ROWS
# ==========================================

d = d.dropna(subset=feature_columns).copy()

print("\nAfter removing initial incomplete rows:")
print("Dataset shape:", d.shape)

print("\nRemaining missing values:")
print(d[feature_columns].isnull().sum().sum())


# ==========================================
# 11. IDENTIFY CONSTANT FEATURES
# ==========================================

numeric_features = d.select_dtypes(include='number')

constant_features = [
    col for col in numeric_features.columns
    if numeric_features[col].nunique() <= 1
]

print("\nConstant features:")
print(constant_features)

print("\nTotal constant features:", len(constant_features))


# ==========================================
# 12. REMOVE CONSTANT FEATURES
# ==========================================

d = d.drop(columns=constant_features)

print("\nAfter removing constant features:")
print("Dataset shape:", d.shape)

print("\nRemaining constant columns:")
print(d.columns[d.nunique() <= 1].tolist())


# ==========================================
# 13. GENERATE RUL TARGET
# ==========================================

# Find the final cycle for each engine
engine_lifetimes = d.groupby('engine_id')['cycle'].max()

# Calculate Remaining Useful Life
d['RUL'] = (
    d['engine_id'].map(engine_lifetimes) - d['cycle']
)

print("\nRUL target generated successfully!")

print("\nSample RUL values:")
print(
    d[['engine_id', 'cycle', 'RUL']].head(10)
)

# RUL statistics
print("\nRUL statistics:")
print(d['RUL'].describe())

# Check final cycle of each engine
print("\nRUL at final cycle:")
print(
    d.groupby('engine_id').tail(1)[
        ['engine_id', 'cycle', 'RUL']
    ].head(10)
)
# ==========================================
# 14. SAVE PROCESSED DATASET
# ==========================================

output_path = (
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

output_path.parent.mkdir(parents=True, exist_ok=True)

d.to_csv(output_path, index=False)

print("\nProcessed dataset saved at:")
print(output_path)