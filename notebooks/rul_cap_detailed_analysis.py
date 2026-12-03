
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed"

datasets = {
    "FD002": "fd002_nasa_test_predictions.csv",
    "FD003": "fd003_nasa_test_predictions.csv",
    "FD004": "fd004_nasa_test_predictions.csv"
}

all_results = []

print("\nDETAILED RUL CAP ANALYSIS")
print("=========================")

for dataset, filename in datasets.items():

    df = pd.read_csv(DATA_DIR / filename)

    actual = df["actual_RUL"]
    original = df["predicted_RUL"]

    # Apply upper prediction limit
    capped = np.minimum(original, 125)

    df["capped_prediction"] = capped
    df["capped_error"] = capped - actual
    df["absolute_error"] = df["capped_error"].abs()

    print(f"\n{dataset}")
    print("-" * 40)

    print("Total engines:", len(df))
    print("Predictions changed by cap:", (original > 125).sum())
    print("Actual RUL above 125:", (actual > 125).sum())

    for group_name, mask in {
        "Actual RUL <= 125": actual <= 125,
        "Actual RUL > 125": actual > 125
    }.items():

        subset = df[mask]

        if len(subset) == 0:
            continue

        mae = mean_absolute_error(
            subset["actual_RUL"],
            subset["capped_prediction"]
        )

        rmse = np.sqrt(
            mean_squared_error(
                subset["actual_RUL"],
                subset["capped_prediction"]
            )
        )

        over = (subset["capped_error"] > 0).sum()
        under = (subset["capped_error"] < 0).sum()

        print(f"\n{group_name}")
        print("Engines:", len(subset))
        print("MAE:", round(mae, 2))
        print("RMSE:", round(rmse, 2))
        print("Overpredictions:", over)
        print("Underpredictions:", under)

        all_results.append({
            "Dataset": dataset,
            "RUL Group": group_name,
            "Engines": len(subset),
            "MAE": mae,
            "RMSE": rmse,
            "Overpredictions": over,
            "Underpredictions": under
        })

output = pd.DataFrame(all_results)

output.to_csv(
    DATA_DIR / "rul_cap_detailed_analysis.csv",
    index=False
)

print("\nSaved: rul_cap_detailed_analysis.csv")
print("\nANALYSIS COMPLETED!")
