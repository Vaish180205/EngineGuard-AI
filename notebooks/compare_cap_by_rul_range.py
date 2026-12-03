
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

results = []

for dataset, filename in datasets.items():

    df = pd.read_csv(DATA_DIR / filename)

    actual = df["actual_RUL"].to_numpy()
    original = df["predicted_RUL"].to_numpy()
    capped = np.minimum(original, 125)

    groups = {
        "RUL <= 125": actual <= 125,
        "RUL > 125": actual > 125
    }

    print(f"\n{dataset} CAP COMPARISON")
    print("-" * 55)

    for group, mask in groups.items():

        if mask.sum() == 0:
            continue

        y = actual[mask]
        pred_original = original[mask]
        pred_capped = capped[mask]

        original_mae = mean_absolute_error(y, pred_original)
        capped_mae = mean_absolute_error(y, pred_capped)

        original_rmse = np.sqrt(
            mean_squared_error(y, pred_original)
        )

        capped_rmse = np.sqrt(
            mean_squared_error(y, pred_capped)
        )

        print(f"\n{group} | Engines: {mask.sum()}")
        print("Original MAE:", round(original_mae, 2))
        print("Capped MAE:", round(capped_mae, 2))
        print("Original RMSE:", round(original_rmse, 2))
        print("Capped RMSE:", round(capped_rmse, 2))

        results.append({
            "Dataset": dataset,
            "RUL Group": group,
            "Engines": int(mask.sum()),
            "Original MAE": original_mae,
            "Capped MAE": capped_mae,
            "Original RMSE": original_rmse,
            "Capped RMSE": capped_rmse,
            "MAE Improvement": original_mae - capped_mae
        })

comparison = pd.DataFrame(results)

comparison.to_csv(
    DATA_DIR / "cap_original_vs_capped_by_range.csv",
    index=False
)

print("\nSAVED: cap_original_vs_capped_by_range.csv")
print("\nPositive MAE Improvement means capping helped.")
print("Negative MAE Improvement means capping hurt.")
