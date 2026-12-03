
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load anomaly results (already contains RUL and Anomaly columns)
d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'anomaly_detection_results.csv'
)

# Divide observations into RUL groups
bins = [-1, 25, 50, 100, float('inf')]
labels = ['0-25', '26-50', '51-100', 'Above 100']

d['RUL_Group'] = pd.cut(
    d['RUL'],
    bins=bins,
    labels=labels
)

# Calculate total observations and anomalies per group
analysis = d.groupby('RUL_Group', observed=False).agg(
    Total_Observations=('Anomaly', 'count'),
    Anomalies=('Anomaly', lambda x: (x == -1).sum())
)

# Calculate anomaly percentage
analysis['Anomaly_Percentage'] = (
    analysis['Anomalies'] / analysis['Total_Observations'] * 100
)

print("\nANOMALY VS RUL ANALYSIS")
print("-----------------------")
print(analysis.round(2))

# Save results
output_path = (
    PROJECT_ROOT / 'data' / 'processed' / 'anomaly_vs_rul.csv'
)

analysis.to_csv(output_path)

print("\nResults saved at:", output_path)
