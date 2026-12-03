
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

CAPS = [None, 100, 125, 150, 175]
RANDOM_STATE = 42

COLUMNS = (
    ["engine_id", "cycle"]
    + [f"op_setting_{i}" for i in range(1, 4)]
    + [f"sensor_{i}" for i in range(1, 22)]
)

SENSOR_COLUMNS = [f"sensor_{i}" for i in range(1, 22)]


def load_data(dataset):

    path = RAW_DIR / f"train_{dataset}.txt"

    df = pd.read_csv(
        path,
        sep=r"\s+",
        header=None
    )

    df = df.iloc[:, :26]
    df.columns = COLUMNS

    return df


def prepare_condition_normalization(train, validation):

    settings = [
        "op_setting_1",
        "op_setting_2",
        "op_setting_3"
    ]

    # Fit scaler only on training engines
    scaler = StandardScaler()

    train_scaled = scaler.fit_transform(train[settings])
    validation_scaled = scaler.transform(validation[settings])

    # Discover six operating conditions using training data
    kmeans = KMeans(
        n_clusters=6,
        random_state=42,
        n_init=10
    )

    train_labels = kmeans.fit_predict(train_scaled)
    validation_labels = kmeans.predict(validation_scaled)

    train_temp = train.copy()
    train_temp["condition"] = train_labels

    sensor_means = {}
    sensor_stds = {}

    for sensor in SENSOR_COLUMNS:

        sensor_means[sensor] = train_temp.groupby(
            "condition"
        )[sensor].mean()

        sensor_stds[sensor] = train_temp.groupby(
            "condition"
        )[sensor].std().replace(0, 1).fillna(1)

    return (
        sensor_means,
        sensor_stds,
        train_labels,
        validation_labels
    )


def create_features(
    df,
    sensor_means=None,
    sensor_stds=None,
    condition_labels=None
):

    data = df.copy()

    # Normalize sensors using training-only condition statistics
    if sensor_means is not None:

        data["condition"] = condition_labels

        for sensor in SENSOR_COLUMNS:

            means = data["condition"].map(
                sensor_means[sensor]
            )

            stds = data["condition"].map(
                sensor_stds[sensor]
            )

            data[sensor] = (
                data[sensor] - means
            ) / stds

        data.drop(columns=["condition"], inplace=True)

    data = data.sort_values(
        ["engine_id", "cycle"]
    ).copy()

    feature_columns = []

    for sensor in SENSOR_COLUMNS:

        grouped = data.groupby("engine_id")[sensor]

        rolling_mean = grouped.transform(
            lambda x: x.rolling(window=3).mean()
        )

        rolling_std = grouped.transform(
            lambda x: x.rolling(window=3).std()
        )

        trend = grouped.diff(2) / 2

        data[f"{sensor}_rolling_mean"] = rolling_mean
        data[f"{sensor}_rolling_std"] = rolling_std
        data[f"{sensor}_trend"] = trend

        feature_columns.extend([
            sensor,
            f"{sensor}_rolling_mean",
            f"{sensor}_rolling_std",
            f"{sensor}_trend"
        ])

    feature_columns.extend([
        "cycle",
        "op_setting_1",
        "op_setting_2",
        "op_setting_3"
    ])

    data = data.dropna().copy()

    return data, feature_columns


def calculate_nasa_score(actual, predicted):

    errors = predicted - actual

    return np.sum(
        np.where(
            errors < 0,
            np.exp(-errors / 13) - 1,
            np.exp(errors / 10) - 1
        )
    )


def run_dataset(dataset):

    print("\n" + "=" * 50)
    print(f"VALIDATION CAP EXPERIMENT: {dataset}")
    print("=" * 50)

    raw = load_data(dataset)

    max_cycles = raw.groupby("engine_id")["cycle"].max()

    # Split by complete engines to avoid engine leakage
    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=0.20,
        random_state=RANDOM_STATE
    )

    train_idx, val_idx = next(
        splitter.split(raw, groups=raw["engine_id"])
    )

    train = raw.iloc[train_idx].copy()
    validation = raw.iloc[val_idx].copy()

    train_ids = set(train["engine_id"].unique())
    val_ids = set(validation["engine_id"].unique())

    assert train_ids.isdisjoint(val_ids)

    # Simulate incomplete engine histories
    rng = np.random.default_rng(RANDOM_STATE)

    truncated_parts = []
    validation_actual = {}

    for engine_id, group in validation.groupby("engine_id"):

        group = group.sort_values("cycle")

        lifetime = int(max_cycles.loc[engine_id])

        maximum_hidden = min(200, lifetime - 3)

        actual_rul = int(
            rng.integers(0, maximum_hidden + 1)
        )

        cutoff = lifetime - actual_rul

        observed = group[
            group["cycle"] <= cutoff
        ].copy()

        if len(observed) < 3:
            continue

        truncated_parts.append(observed)
        validation_actual[engine_id] = actual_rul

    validation = pd.concat(
        truncated_parts,
        ignore_index=True
    )

    print("Training engines:", len(train_ids))
    print("Validation engines:", len(validation_actual))

    # Multi-condition datasets need condition normalization
    if dataset in ["FD002", "FD004"]:

        (
            sensor_means,
            sensor_stds,
            train_labels,
            val_labels
        ) = prepare_condition_normalization(
            train,
            validation
        )

        train_features, feature_columns = create_features(
            train,
            sensor_means,
            sensor_stds,
            train_labels
        )

        val_features, _ = create_features(
            validation,
            sensor_means,
            sensor_stds,
            val_labels
        )

    else:

        train_features, feature_columns = create_features(train)

        val_features, _ = create_features(validation)

    # Generate RUL labels from complete training trajectories
    train_features["RUL"] = (
        train_features["engine_id"].map(max_cycles)
        - train_features["cycle"]
    )

    X_train = train_features[feature_columns]
    y_train = train_features["RUL"]

    # Keep only the latest observation for each validation engine
    val_features = (
        val_features.sort_values(["engine_id", "cycle"])
        .groupby("engine_id")
        .tail(1)
        .copy()
    )

    X_val = val_features[feature_columns]

    y_val = np.array([
        validation_actual[engine_id]
        for engine_id in val_features["engine_id"]
    ])

    model = RandomForestRegressor(
        n_estimators=80,
        max_depth=18,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    original_predictions = model.predict(X_val)

    print("\nValidation predictions:", len(y_val))

    dataset_results = []

    for cap in CAPS:

        if cap is None:
            predictions = original_predictions.copy()
            method = "Uncapped"

        else:
            predictions = np.minimum(
                original_predictions,
                cap
            )
            method = f"Cap {cap}"

        mae = mean_absolute_error(
            y_val,
            predictions
        )

        rmse = np.sqrt(
            mean_squared_error(
                y_val,
                predictions
            )
        )

        nasa_score = calculate_nasa_score(
            y_val,
            predictions
        )

        dataset_results.append({
            "Dataset": dataset,
            "Method": method,
            "Cap": cap if cap is not None else "None",
            "Validation Engines": len(y_val),
            "MAE": mae,
            "RMSE": rmse,
            "NASA Score": nasa_score
        })

        print(
            f"{method:10s} | "
            f"MAE: {mae:7.2f} | "
            f"RMSE: {rmse:7.2f} | "
            f"NASA Score: {nasa_score:12.2f}"
        )

    return dataset_results


# Run all four datasets
all_results = []

for dataset in ["FD001", "FD002", "FD003", "FD004"]:

    all_results.extend(
        run_dataset(dataset)
    )


# Save combined results
final_results = pd.DataFrame(all_results)

output_path = (
    PROCESSED_DIR / "validation_cap_selection.csv"
)

final_results.to_csv(
    output_path,
    index=False
)

print("\n" + "=" * 60)
print("VALIDATION CAP EXPERIMENT COMPLETED")
print("=" * 60)

print("\nBEST MAE METHOD PER DATASET")

for dataset in ["FD001", "FD002", "FD003", "FD004"]:

    subset = final_results[
        final_results["Dataset"] == dataset
    ]

    best = subset.loc[
        subset["MAE"].idxmin()
    ]

    print(
        dataset,
        "->",
        best["Method"],
        "| MAE:",
        round(best["MAE"], 2)
    )

print("\nSaved:", output_path)
