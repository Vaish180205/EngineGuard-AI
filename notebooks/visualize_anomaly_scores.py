
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'anomaly_score_results.csv'
)

normal = d[d['Anomaly'] == 1]
anomalies = d[d['Anomaly'] == -1]

plt.figure(figsize=(10, 6))

plt.hist(
    normal['Anomaly_Score'],
    bins=50,
    alpha=0.7,
    label='Normal'
)

plt.hist(
    anomalies['Anomaly_Score'],
    bins=50,
    alpha=0.7,
    label='Anomalies'
)

plt.axvline(0, linestyle='--', label='Decision Boundary')

plt.xlabel('Anomaly Score')
plt.ylabel('Number of Observations')
plt.title('Isolation Forest - Anomaly Score Distribution')
plt.legend()
plt.tight_layout()

plt.savefig(
    PROJECT_ROOT / 'data' / 'processed' / 'anomaly_score_distribution.png',
    dpi=300
)

plt.show()
