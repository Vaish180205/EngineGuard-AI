
import pandas as pd
import numpy as np

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed"

# Load predictions
df = pd.read_csv(
    DATA_DIR / "fd003_nasa_test_predictions.csv"
)

df["absolute_error"] = df["error"].abs()

print("\nFD003 ERROR ANALYSIS")
print("--------------------")

# Overprediction and underprediction
over = (df["error"] > 0).sum()
under = (df["error"] < 0).sum()
exact = (df["error"] == 0).sum()

print("Total engines:", len(df))
print("Overpredictions:", over)
print("Underpredictions:", under)
print("Exact predictions:", exact)

# Largest errors
print("\nTOP 10 LARGEST PREDICTION ERRORS")
print("--------------------------------")

print(
    df.sort_values("absolute_error", ascending=False)
    [["engine_id", "actual_RUL", "predicted_RUL", "error"]]
    .head(10)
    .round(2)
    .to_string(index=False)
)

# Error by actual RUL range
bins = [0, 25, 50, 100, 150, 200, np.inf]
labels = ["0-25", "26-50", "51-100", "101-150", "151-200", "200+"]

df["RUL_Range"] = pd.cut(
    df["actual_RUL"],
    bins=bins,
    labels=labels,
    include_lowest=True
)

print("\nERROR BY ACTUAL RUL RANGE")
print("-------------------------")

range_analysis = df.groupby(
    "RUL_Range", observed=False
).agg(
    Engines=("engine_id", "count"),
    MAE=("absolute_error", "mean"),
    Mean_Error=("error", "mean")
).round(2)

print(range_analysis)

# Overall statistics
print("\nOVERALL ERROR STATISTICS")
print("------------------------")
print("MAE:", round(df["absolute_error"].mean(), 2))
print("Median error:", round(df["absolute_error"].median(), 2))
print("Largest error:", round(df["absolute_error"].max(), 2))

# Save results
df.sort_values(
    "absolute_error", ascending=False
).to_csv(
    DATA_DIR / "fd003_error_analysis.csv",
    index=False
)

range_analysis.to_csv(
    DATA_DIR / "fd003_error_by_rul_range.csv"
)

print("\nFD003 error analysis saved successfully!")
