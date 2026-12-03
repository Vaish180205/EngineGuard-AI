
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = PROJECT_ROOT / "models"
DATA_PATH = PROJECT_ROOT / "data"

TRAIN_FEATURES_PATH = (
    DATA_PATH / "processed" / "train_FD001_features.csv"
)

TEST_DATA_PATH = DATA_PATH / "raw" / "test_FD001.txt"


# --------------------------------------------------
# APP INITIALIZATION
# --------------------------------------------------

app = FastAPI(
    title="EngineGuard AI API",
    description="Engine health monitoring and RUL prediction using NASA C-MAPSS FD001 data.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# LOAD TRAINED MODELS
# --------------------------------------------------

try:
    rul_model = joblib.load(
        MODEL_PATH / "random_forest_capped_fd001.pkl"
    )

    anomaly_model = joblib.load(
        MODEL_PATH / "validated_healthy_baseline.pkl"
    )

    training_data = pd.read_csv(TRAIN_FEATURES_PATH)

    MODEL_FEATURES = [
        column
        for column in training_data.columns
        if column not in ["RUL", "engine_id"]
    ]

except Exception as error:
    raise RuntimeError(
        f"Could not load EngineGuard AI models or features: {error}"
    )


ANOMALY_FEATURES = [
    "sensor_4",
    "sensor_7",
    "sensor_9",
    "sensor_11",
    "sensor_15"
]

RAW_COLUMNS = (
    ["engine_id", "cycle"]
    + [f"op_setting_{i}" for i in range(1, 4)]
    + [f"sensor_{i}" for i in range(1, 22)]
)


# --------------------------------------------------
# INPUT SCHEMA
# --------------------------------------------------

class PredictionRequest(BaseModel):
    readings: list[dict[str, float]]


# --------------------------------------------------
# FEATURE ENGINEERING
# --------------------------------------------------

def create_features(data: pd.DataFrame) -> pd.DataFrame:

    data = data.copy()

    data = data.sort_values(
        ["engine_id", "cycle"]
    ).reset_index(drop=True)

    for i in range(1, 22):

        sensor = f"sensor_{i}"

        grouped = data.groupby("engine_id")[sensor]

        data[f"{sensor}_rolling_mean"] = grouped.transform(
            lambda values: values.rolling(window=3).mean()
        )

        data[f"{sensor}_rolling_std"] = grouped.transform(
            lambda values: values.rolling(window=3).std()
        )

        data[f"{sensor}_trend"] = grouped.diff()

    data = data.dropna().copy()

    return data


# --------------------------------------------------
# PREDICTION LOGIC
# --------------------------------------------------

def run_prediction(data: pd.DataFrame):

    if data.empty:
        raise ValueError("No valid sensor readings were provided.")

    missing_columns = [
        column
        for column in RAW_COLUMNS
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    data = data[RAW_COLUMNS].copy()

    if data.isnull().any().any():
        raise ValueError("Sensor readings contain missing values.")

    if not np.isfinite(data.to_numpy(dtype=float)).all():
        raise ValueError("Sensor readings contain invalid numeric values.")

    features = create_features(data)

    if features.empty:
        raise ValueError(
            "Each engine needs at least 3 consecutive sensor readings."
        )

    latest = (
        features.groupby("engine_id")
        .tail(1)
        .copy()
    )

    X_rul = latest[MODEL_FEATURES]

    X_anomaly = latest[ANOMALY_FEATURES]

    rul_predictions = rul_model.predict(X_rul)

    anomaly_predictions = anomaly_model.predict(X_anomaly)

    anomaly_scores = anomaly_model.decision_function(X_anomaly)

    results = []

    for index, (_, row) in enumerate(latest.iterrows()):

        predicted_rul = max(0.0, float(rul_predictions[index]))

        anomaly_status = (
            "Unusual"
            if anomaly_predictions[index] == -1
            else "Normal"
        )

        if predicted_rul <= 25:
            health_status = "Critical"
        elif predicted_rul <= 60:
            health_status = "Warning"
        else:
            health_status = "Healthy"

        results.append({
            "engine_id": int(row["engine_id"]),
            "latest_cycle": int(row["cycle"]),
            "predicted_rul": round(predicted_rul, 2),
            "rul_unit": "simulation cycles",
            "anomaly_status": anomaly_status,
            "anomaly_score": round(float(anomaly_scores[index]), 5),
            "health_status": health_status
        })

    return results


# --------------------------------------------------
# API ROUTES
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "Welcome to EngineGuard AI",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():

    return {
        "api_status": "healthy",
        "rul_model_loaded": rul_model is not None,
        "anomaly_model_loaded": anomaly_model is not None,
        "model_features": len(MODEL_FEATURES)
    }


@app.get("/sample-engines")
def sample_engines():

    if not TEST_DATA_PATH.exists():
        raise HTTPException(
            status_code=404,
            detail="NASA FD001 test dataset not found."
        )

    data = pd.read_csv(
        TEST_DATA_PATH,
        sep=r"\s+",
        header=None
    )

    data.columns = RAW_COLUMNS

    return {
        "dataset": "NASA C-MAPSS FD001",
        "engines": sorted(
            data["engine_id"].astype(int).unique().tolist()
        )
    }


@app.get("/sample-engine/{engine_id}")
def get_sample_engine(engine_id: int):

    if not TEST_DATA_PATH.exists():
        raise HTTPException(
            status_code=404,
            detail="NASA FD001 test dataset not found."
        )

    data = pd.read_csv(
        TEST_DATA_PATH,
        sep=r"\s+",
        header=None
    )

    data.columns = RAW_COLUMNS

    engine_data = data[
        data["engine_id"] == engine_id
    ]

    if engine_data.empty:
        raise HTTPException(
            status_code=404,
            detail="Engine ID not found."
        )

    return {
        "engine_id": engine_id,
        "readings": engine_data.to_dict(orient="records")
    }


@app.post("/predict")
def predict(request: PredictionRequest):

    try:

        data = pd.DataFrame(request.readings)

        results = run_prediction(data)

        return {
            "dataset": "NASA C-MAPSS FD001",
            "number_of_engines": len(results),
            "results": results,
            "note": (
                "RUL is measured in simulated cycles. "
                "An unusual reading indicates deviation from "
                "the learned healthy baseline, not a confirmed fault."
            )
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
