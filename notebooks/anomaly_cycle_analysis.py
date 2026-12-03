
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed'
    / 'anomaly_detection_results.csv'
)

# Select Engine 9
engine = d[d['engine_id'] == 9].copy()

# Separate anomalous observations
anomalies = engine[engine['Anomaly'] == -1]

print("ENGINE 9 ANOMALY ANALYSIS")
print("-------------------------")

print("Total observations:", len(engine))
print("Anomalies detected:", len(anomalies))

print("\nANOMALOUS CYCLES AND SENSOR READINGS")
print("-----------------------------------")

columns = [
    'engine_id',
    'cycle',
    'sensor_4',
    'sensor_7',
    'sensor_9',
    'sensor_11',
    'sensor_15'
]

print(
    anomalies[columns]
    .sort_values('cycle')
    .to_string(index=False)
)

# Save results
output_path = (
    PROJECT_ROOT / 'data' / 'processed'
    / 'engine_9_anomalies.csv'
)

anomalies[columns].to_csv(output_path, index=False)

print("\nSaved at:", output_path)
