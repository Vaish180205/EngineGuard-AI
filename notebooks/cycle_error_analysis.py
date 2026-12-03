import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load test dataset
test = pd.read_csv(
    PROJECT_ROOT / 'data' / 'raw' / 'test_FD001.txt',
    sep=r'\s+',
    header=None
)

test.columns = (
    ['engine_id', 'cycle']
    + [f'op_setting_{i}' for i in range(1, 4)]
    + [f'sensor_{i}' for i in range(1, 22)]
)

# Find final cycle of every engine
final_cycles = (
    test.groupby('engine_id')['cycle']
    .max()
    .reset_index()
)

final_cycles.columns = ['Engine_ID', 'Final_Cycle']

# Load predictions
results = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'nasa_test_predictions.csv'
)

# Combine cycle information with predictions
analysis = results.merge(
    final_cycles,
    on='Engine_ID'
)

analysis['Error'] = (
    analysis['Predicted_RUL'] - analysis['Actual_RUL']
)

analysis['Absolute_Error'] = analysis['Error'].abs()

# Display results
print("\nCYCLE VS PREDICTION ERROR")
print("-------------------------")

print(
    analysis[
        ['Engine_ID', 'Final_Cycle', 'Actual_RUL',
         'Predicted_RUL', 'Error']
    ].head(15).to_string(index=False)
)

print("\nCORRELATION BETWEEN FINAL CYCLE AND ERROR")
print(
    analysis[
        ['Final_Cycle', 'Actual_RUL',
         'Predicted_RUL', 'Error', 'Absolute_Error']
    ].corr().round(3)
)

# Graph 1: Final cycle vs absolute prediction error
plt.figure(figsize=(9, 6))

plt.scatter(
    analysis['Final_Cycle'],
    analysis['Absolute_Error'],
    alpha=0.7
)

plt.xlabel('Final Operating Cycle')
plt.ylabel('Absolute Prediction Error')
plt.title('Final Cycle vs RUL Prediction Error')
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()

# Graph 2: Final cycle vs actual and predicted RUL
plt.figure(figsize=(9, 6))

plt.scatter(
    analysis['Final_Cycle'],
    analysis['Actual_RUL'],
    label='Actual RUL',
    alpha=0.7
)

plt.scatter(
    analysis['Final_Cycle'],
    analysis['Predicted_RUL'],
    label='Predicted RUL',
    alpha=0.7
)

plt.xlabel('Final Operating Cycle')
plt.ylabel('RUL (Cycles)')
plt.title('Final Cycle vs Actual and Predicted RUL')
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()