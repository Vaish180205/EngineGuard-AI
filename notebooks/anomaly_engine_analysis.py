
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load anomaly detection results
d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed'
    / 'anomaly_detection_results.csv'
)

# Count total and anomalous observations per engine
engine_analysis = d.groupby('engine_id').agg(
    Total_Observations=('Anomaly', 'count'),
    Anomalies=('Anomaly', lambda x: (x == -1).sum())
)

# Calculate anomaly percentage
engine_analysis['Anomaly_Percentage'] = (
    engine_analysis['Anomalies']
    / engine_analysis['Total_Observations']
) * 100

# Sort engines by anomaly count
engine_analysis = engine_analysis.sort_values(
    by='Anomalies',
    ascending=False
)

print("\nTOP 15 ENGINES WITH MOST ANOMALIES")
print("----------------------------------")

print(
    engine_analysis.head(15).round(2).to_string()
)

print("\nOVERALL ENGINE ANALYSIS")
print("-----------------------")
print("Total engines:", len(engine_analysis))
print(
    "Engines with at least one anomaly:",
    (engine_analysis['Anomalies'] > 0).sum()
)

print(
    "Average anomalies per engine:",
    round(engine_analysis['Anomalies'].mean(), 2)
)

# Save results
output_path = (
    PROJECT_ROOT / 'data' / 'processed'
    / 'engine_anomaly_summary.csv'
)

engine_analysis.to_csv(output_path)

print("\nResults saved at:", output_path)
