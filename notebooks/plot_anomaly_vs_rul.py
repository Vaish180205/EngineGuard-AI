
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'anomaly_vs_rul.csv'
)

plt.figure(figsize=(9, 5))

plt.bar(
    d['RUL_Group'],
    d['Anomaly_Percentage']
)

plt.xlabel('Remaining Useful Life (RUL) Range')
plt.ylabel('Anomaly Percentage (%)')
plt.title('Anomaly Frequency vs Remaining Useful Life')

plt.tight_layout()

plt.savefig(
    PROJECT_ROOT / 'data' / 'processed' / 'anomaly_vs_rul.png',
    dpi=300
)

plt.show()
