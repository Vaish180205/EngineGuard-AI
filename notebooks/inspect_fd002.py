
import pandas as pd
from pathlib import Path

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

print("\nFD002 DATASET OVERVIEW")
print("----------------------")

print("Total observations:", len(d))
print("Total engines:", d['engine_id'].nunique())
print("Total columns:", len(d.columns))

print("\nOPERATING SETTINGS")
print("------------------")

settings = [
    'op_setting_1',
    'op_setting_2',
    'op_setting_3'
]

print(d[settings].describe())

print("\nUNIQUE OPERATING CONDITIONS")
print("---------------------------")

conditions = d[settings].round(3).drop_duplicates()

print("Unique combinations:", len(conditions))
print(conditions.head(15).to_string(index=False))

print("\nENGINE LIFETIME SUMMARY")
print("-----------------------")

lifetimes = d.groupby('engine_id')['cycle'].max()

print(lifetimes.describe())

print("\nFD002 inspection completed!")
