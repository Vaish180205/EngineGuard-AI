
import pandas as pd
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load capped model predictions
d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'capped_rf_test_predictions.csv'
)

# Calculate prediction errors
d['Error'] = d['Predicted_RUL'] - d['Actual_RUL']
d['Absolute_Error'] = d['Error'].abs()

# Classify predictions
d['Prediction_Type'] = np.where(
    d['Error'] > 0,
    'Overprediction',
    np.where(d['Error'] < 0, 'Underprediction', 'Exact')
)

print("\nCAPPED MODEL - ERROR ANALYSIS")
print("-----------------------------")

print("Total engines:", len(d))
print("Overpredictions:", (d['Error'] > 0).sum())
print("Underpredictions:", (d['Error'] < 0).sum())
print("Exact predictions:", (d['Error'] == 0).sum())

print("\nAverage absolute error:", round(d['Absolute_Error'].mean(), 2))

# Largest errors
print("\n10 LARGEST PREDICTION ERRORS")
print("----------------------------")

worst = d.sort_values(
    'Absolute_Error',
    ascending=False
).head(10)

print(
    worst[
        ['Engine_ID', 'Actual_RUL', 'Predicted_RUL', 'Error', 'Absolute_Error']
    ].to_string(index=False)
)

# Performance for engines with actual RUL above 125
above_125 = d[d['Actual_RUL'] > 125]
at_or_below_125 = d[d['Actual_RUL'] <= 125]

print("\nPERFORMANCE BY ACTUAL RUL GROUP")
print("-------------------------------")

for name, group in [
    ('Actual RUL > 125', above_125),
    ('Actual RUL <= 125', at_or_below_125)
]:
    if len(group) > 0:
        print(f"\n{name}")
        print("Engines:", len(group))
        print(
            "MAE:",
            round(group['Absolute_Error'].mean(), 2)
        )
        print(
            "Average predicted RUL:",
            round(group['Predicted_RUL'].mean(), 2)
        )
        print(
            "Average actual RUL:",
            round(group['Actual_RUL'].mean(), 2)
        )

# Save detailed analysis
output_path = (
    PROJECT_ROOT / 'data' / 'processed' / 'capped_error_analysis.csv'
)

d.to_csv(output_path, index=False)

print("\nDetailed error analysis saved at:", output_path)
