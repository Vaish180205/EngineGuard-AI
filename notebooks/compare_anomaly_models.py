
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load both results
original = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed'
    / 'anomaly_detection_results.csv'
)

scaled = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed'
    / 'anomaly_detection_scaled_results.csv'
)

# Compare anomaly flags
original_flags = original['Anomaly']
scaled_flags = scaled['Anomaly_Scaled']

same = (original_flags == scaled_flags).sum()
different = (original_flags != scaled_flags).sum()

print("\nANOMALY MODEL COMPARISON")
print("------------------------")

print("Total observations:", len(original))
print("Same classifications:", same)
print("Different classifications:", different)

print(
    "Agreement percentage:",
    round(same / len(original) * 100, 2),
    "%"
)

# Compare anomalies in each model
original_anomalies = set(
    original.loc[original_flags == -1, 'engine_id'].astype(str)
)

scaled_anomalies = set(
    scaled.loc[scaled_flags == -1, 'engine_id'].astype(str)
)

print("\nOriginal model anomaly observations:",
      (original_flags == -1).sum())

print("Scaled model anomaly observations:",
      (scaled_flags == -1).sum())

# Confusion-style comparison
comparison = pd.crosstab(
    original_flags,
    scaled_flags,
    rownames=['Original'],
    colnames=['Scaled']
)

print("\nCLASSIFICATION COMPARISON")
print(comparison)

# Save observation-level comparison
result = pd.DataFrame({
    'engine_id': original['engine_id'],
    'cycle': original['cycle'],
    'Original_Anomaly': original_flags,
    'Scaled_Anomaly': scaled_flags
})

result.to_csv(
    PROJECT_ROOT / 'data' / 'processed'
    / 'anomaly_model_comparison.csv',
    index=False
)

print("\nComparison saved successfully!")
