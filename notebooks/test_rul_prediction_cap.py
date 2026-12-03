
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

CAP = 125

print("\nRUL PREDICTION CAP EXPERIMENT")
print("-----------------------------")
print("Prediction limit:", CAP, "cycles")

results = []

for dataset, filename in datasets.items():

    df = pd.read_csv(DATA_DIR / filename)

    actual = df["actual_RUL"].to_numpy()
    original = df["predicted_RUL"].to_numpy()

    # Restrict predictions to a maximum of 125
    capped = np.clip(original, 0, CAP)

    for method, predicted in [
        ("Original", original),
        ("Clipped at 125", capped)
    ]:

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

        results.append({
            "Dataset": dataset,
            "Method": method,
            "MAE": mae,
            "RMSE": rmse,
            "NASA Score": nasa_score
        })

comparison = pd.DataFrame(results)

print("\nRESULTS")
print("-------")
print(comparison.round(2).to_string(index=False))

comparison.to_csv(
    DATA_DIR / "rul_cap_experiment.csv",
    index=False
)

print("\nSaved: rul_cap_experiment.csv")
print("\nEXPERIMENT COMPLETED!")
