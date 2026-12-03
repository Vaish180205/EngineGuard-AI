
import pandas as pd

# Column names
columns = (
    ["engine_id", "cycle"]
    + [f"setting_{i}" for i in range(1, 4)]
    + [f"sensor_{i}" for i in range(1, 22)]
)

# Load FD001 training data
data = pd.read_csv(
    "data/raw/train_FD001.txt",
    sep=r"\s+",
    header=None,
    names=columns
)

# Display basic information
print("First 5 rows:")
print(data.head())

print("\nDataset shape:")
print(data.shape)

print("\nDataset information:")
print(data.info())

print("\nMissing values:")
print(data.isnull().sum())
