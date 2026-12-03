
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed"

# FD001: Previously evaluated uncapped Random Forest with cycle
results = [{
    "Dataset": "FD001",
    "Operating Conditions": 1,
    "Degradation Modes": 1,
    "Test Engines": 100,
    "MAE": 21.55,
    "RMSE": 29.49,
    "NASA Score": 34053.43
}]

# FD002, FD003 and FD004: Load actual NASA test predictions
datasets = {
    "FD002": "fd002_nasa_test_predictions.csv",
    "FD003": "fd003_nasa_test_predictions.csv",
    "FD004": "fd004_nasa_test_predictions.csv"
}

complexity = {
    "FD002": (6, 1),
    "FD003": (1, 2),
    "FD004": (6, 2)
}

print("\nENGINEGUARD AI")
print("ALL DATASET COMPARISON")
print("----------------------")

for dataset, filename in datasets.items():

    df = pd.read_csv(DATA_DIR / filename)

    actual = df["actual_RUL"].to_numpy()
    predicted = df["predicted_RUL"].to_numpy()

    errors = predicted - actual

    mae = mean_absolute_error(actual, predicted)

    rmse = np.sqrt(
        mean_squared_error(actual, predicted)
    )

    nasa_score = np.sum(
        np.where(
            errors < 0,
            np.exp(-errors / 13) - 1,
            np.exp(errors / 10) - 1
        )
    )

    operating_conditions, degradation_modes = complexity[dataset]

    results.append({
        "Dataset": dataset,
        "Operating Conditions": operating_conditions,
        "Degradation Modes": degradation_modes,
        "Test Engines": len(df),
        "MAE": mae,
        "RMSE": rmse,
        "NASA Score": nasa_score
    })

# Create comparison table
comparison = pd.DataFrame(results)

print("\nFINAL COMPARISON")
print("----------------")

print(
    comparison.round(2).to_string(index=False)
)

# Save results
comparison.to_csv(
    DATA_DIR / "all_datasets_comparison.csv",
    index=False
)

print("\nSaved: all_datasets_comparison.csv")

# Additional overall observation
print("\nBEST MAE")
print("--------")

best = comparison.loc[comparison["MAE"].idxmin()]

print(
    best["Dataset"],
    "with MAE:",
    round(best["MAE"], 2)
)

print("\nCOMPARISON COMPLETED!")
