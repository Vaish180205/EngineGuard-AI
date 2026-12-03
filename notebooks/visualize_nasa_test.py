import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load saved predictions
results = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'nasa_test_predictions.csv'
)

# Calculate errors
results['Error'] = (
    results['Predicted_RUL'] - results['Actual_RUL']
)

# Prediction summary
print("\nPREDICTION ANALYSIS")
print("-------------------")
print("Total engines:", len(results))
print("Overpredictions:", (results['Error'] > 0).sum())
print("Underpredictions:", (results['Error'] < 0).sum())

print("\n10 LARGEST PREDICTION ERRORS")
print(
    results.assign(
        Absolute_Error=results['Error'].abs()
    )
    .sort_values('Absolute_Error', ascending=False)
    .head(10)
    .to_string(index=False)
)

# Graph 1: Actual vs Predicted
plt.figure(figsize=(9, 6))

plt.scatter(
    results['Actual_RUL'],
    results['Predicted_RUL'],
    alpha=0.7
)

plt.plot(
    [0, 150],
    [0, 150],
    'r--',
    label='Perfect Prediction'
)

plt.xlabel('Actual RUL')
plt.ylabel('Predicted RUL')
plt.title('Actual vs Predicted RUL - NASA Test Data')
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()

# Graph 2: Prediction errors
plt.figure(figsize=(10, 5))

plt.bar(
    results['Engine_ID'],
    results['Error']
)

plt.axhline(0, linestyle='--')

plt.xlabel('Engine ID')
plt.ylabel('Prediction Error (Cycles)')
plt.title('Prediction Errors Across 100 Engines')
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()