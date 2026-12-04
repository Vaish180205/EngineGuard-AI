
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from time import perf_counter
from typing import Literal

import shap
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

TRAIN_FEATURES_PATH = DATA_PATH / "processed" / "train_FD001_features.csv"
TEST_DATA_PATH = DATA_PATH / "raw" / "test_FD001.txt"
TEST_PREDICTIONS_PATH = DATA_PATH / "processed" / "capped_rf_test_predictions.csv"
MODEL_METRICS_PATH = DATA_PATH / "processed" / "final_model_comparison.csv"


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

FRONTEND_SENSOR_IDS = (2, 3, 4, 7, 11, 8, 9, 12, 15, 21)


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

@lru_cache(maxsize=1)
def load_test_data() -> pd.DataFrame:

    if not TEST_DATA_PATH.exists():
        raise HTTPException(
            status_code=503,
            detail="NASA FD001 test dataset not found.",
        )

    data = pd.read_csv(TEST_DATA_PATH, sep=r"\s+", header=None)

    if data.shape[1] != len(RAW_COLUMNS):
        raise RuntimeError(
            f"Expected {len(RAW_COLUMNS)} columns in NASA FD001 test data, "
            f"found {data.shape[1]}."
        )

    data.columns = RAW_COLUMNS

    return data.sort_values(
        ["engine_id", "cycle"]
    ).reset_index(drop=True)


def engine_readings(engine_id: int) -> pd.DataFrame:

    data = load_test_data()

    engine = data[data["engine_id"] == engine_id].copy()

    if engine.empty:
        raise HTTPException(
            status_code=404,
            detail="Engine ID not found."
        )

    return engine


def prediction_response(result: dict, latency_ms: float) -> dict:

    rul = float(result["predicted_rul"])

    if rul <= 25:
        health = "critical"
    elif rul <= 60:
        health = "watch"
    else:
        health = "healthy"

    return {
        "engine_id": int(result["engine_id"]),
        "predicted_rul": rul,
        "model": "Random Forest (capped FD001)",
        "health": health,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "latency_ms": round(latency_ms, 2),
    }


# --------------------------------------------------
# INPUT SCHEMAS
# --------------------------------------------------

class PredictionRequest(BaseModel):
    readings: list[dict[str, float]]


class SensorPredictionRequest(BaseModel):
    sensors: dict[str, list[float]]


class HealthResponse(BaseModel):
    status: str


class EngineSummaryResponse(BaseModel):
    engine_id: int
    cycles: int


class SensorSeriesResponse(BaseModel):
    engine_id: int
    cycles: list[int]
    data: dict[str, list[float]]
    simulated: bool | None = None


class PredictionResponse(BaseModel):
    engine_id: int
    predicted_rul: float
    lower: float | None = None
    upper: float | None = None
    model: str
    health: Literal["healthy", "watch", "critical"]
    timestamp: str
    latency_ms: float | None = None
    degradation_trend: Literal["stable", "slowing", "accelerating"] | None = None


class ModelMetricResponse(BaseModel):
    model: str
    mae: float | None
    rmse: float | None
    nasa_score: float | None


class AnomalyResponse(BaseModel):
    engine_id: int
    cycle: int
    score: float
    sensors: list[str] | None = None


class EvalPointResponse(BaseModel):
    cycle: int
    actual_rul: float
    predicted_rul: float


class ExplanationContributionResponse(BaseModel):
    feature: str
    shap: float


class ExplanationResponse(BaseModel):
    engine_id: int
    base_value: float
    contributions: list[ExplanationContributionResponse]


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

    return data.dropna().copy()


# --------------------------------------------------
# CACHED SHAP EXPLAINER
# --------------------------------------------------

@lru_cache(maxsize=1)
def get_shap_explainer():

    return shap.TreeExplainer(
        rul_model,
        feature_perturbation="tree_path_dependent",
        model_output="raw",
    )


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
# GENERAL API ROUTES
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


# --------------------------------------------------
# FRONTEND API ROUTES
# --------------------------------------------------

@app.get("/api/health", response_model=HealthResponse)
def frontend_health():

    return {"status": "healthy"}


@app.get("/api/engines", response_model=list[EngineSummaryResponse])
def frontend_engines():

    data = load_test_data()

    return [
        {
            "engine_id": int(engine_id),
            "cycles": int(engine["cycle"].nunique()),
        }
        for engine_id, engine in data.groupby("engine_id", sort=True)
    ]


@app.get(
    "/api/engines/{engine_id}/sensors",
    response_model=SensorSeriesResponse,
    response_model_exclude_unset=True,
)
def frontend_sensors(engine_id: int):

    engine = engine_readings(engine_id)

    return {
        "engine_id": engine_id,
        "cycles": engine["cycle"].astype(int).tolist(),
        "data": {
            f"s_{sensor_id}": engine[f"sensor_{sensor_id}"].astype(float).tolist()
            for sensor_id in FRONTEND_SENSOR_IDS
        },
    }


@app.get(
    "/api/engines/{engine_id}/prediction",
    response_model=PredictionResponse | None,
    response_model_exclude_unset=True,
)
def frontend_prediction(engine_id: int):

    engine = engine_readings(engine_id)
    started = perf_counter()

    try:
        results = run_prediction(engine)

    except ValueError as error:

        if "at least 3 consecutive" in str(error):
            return None

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    if not results:
        return None

    return prediction_response(
        results[0],
        (perf_counter() - started) * 1000
    )


@app.get(
    "/api/models/metrics",
    response_model=list[ModelMetricResponse]
)
def frontend_model_metrics():

    if not MODEL_METRICS_PATH.exists():
        return []

    metrics = pd.read_csv(MODEL_METRICS_PATH)

    required = {"Model", "MAE", "RMSE", "NASA_Score"}

    if not required.issubset(metrics.columns):
        raise RuntimeError(
            f"Model metrics file is missing columns: "
            f"{sorted(required.difference(metrics.columns))}"
        )

    def metric_value(value):
        return None if pd.isna(value) else float(value)

    return [
        {
            "model": str(row["Model"]),
            "mae": metric_value(row["MAE"]),
            "rmse": metric_value(row["RMSE"]),
            "nasa_score": metric_value(row["NASA_Score"]),
        }
        for _, row in metrics.iterrows()
    ]


@app.get(
    "/api/anomalies",
    response_model=list[AnomalyResponse],
    response_model_exclude_unset=True,
)
def frontend_anomalies():

    data = load_test_data()

    anomaly_features = data[ANOMALY_FEATURES]

    labels = anomaly_model.predict(anomaly_features)
    scores = anomaly_model.decision_function(anomaly_features)

    return [
        {
            "engine_id": int(row.engine_id),
            "cycle": int(row.cycle),
            "score": round(-float(scores[index]), 5),
        }
        for index, row in enumerate(data.itertuples(index=False))
        if labels[index] == -1
    ]


@app.get(
    "/api/engines/{engine_id}/evaluation",
    response_model=list[EvalPointResponse],
)
def frontend_evaluation(engine_id: int):

    if not TEST_PREDICTIONS_PATH.exists() or not TEST_DATA_PATH.exists():
        return []

    predictions = pd.read_csv(TEST_PREDICTIONS_PATH)

    required = {"Engine_ID", "Actual_RUL", "Predicted_RUL"}

    if not required.issubset(predictions.columns):
        raise RuntimeError(
            f"Test predictions file is missing columns: "
            f"{sorted(required.difference(predictions.columns))}"
        )

    selected = predictions[
        predictions["Engine_ID"] == engine_id
    ]

    if selected.empty:
        return []

    engine = engine_readings(engine_id)
    final_cycle = int(engine["cycle"].max())

    return [
        {
            "cycle": final_cycle,
            "actual_rul": float(row["Actual_RUL"]),
            "predicted_rul": float(row["Predicted_RUL"]),
        }
        for _, row in selected.iterrows()
    ]


# --------------------------------------------------
# SHAP EXPLANATION ENDPOINT
# --------------------------------------------------

@app.get(
    "/api/engines/{engine_id}/explanation",
    response_model=ExplanationResponse,
)
def frontend_explanation(engine_id: int):

    engine = engine_readings(engine_id)

    features = create_features(engine)

    if features.empty:
        raise HTTPException(
            status_code=400,
            detail="Not enough sensor readings for SHAP explanation.",
        )

    latest = features.tail(1).copy()

    return create_explanations(latest)[0]


@app.get(
    "/api/explanations",
    response_model=list[ExplanationResponse],
)
def frontend_explanations():

    # Load test sensor readings for all engines
    test_data = load_test_data()

    # Generate the same features used by the RUL model
    features = create_features(test_data)

    if features.empty:
        raise HTTPException(
            status_code=400,
            detail="No engine features available for SHAP explanations.",
        )

    # Keep only the latest reading for each engine
    latest = (
        features.sort_values(["engine_id", "cycle"])
        .groupby("engine_id")
        .tail(1)
        .sort_values("engine_id")
        .reset_index(drop=True)
    )

    X = latest[MODEL_FEATURES]

    # Reuse the cached SHAP explainer
    explainer = get_shap_explainer()

    # Calculate SHAP values for all engines in one batch
    shap_values = np.asarray(explainer.shap_values(X))

    # Handle a possible extra output dimension
    if shap_values.ndim == 3:
        shap_values = shap_values[:, :, 0]

    base_value = float(
        np.asarray(explainer.expected_value).reshape(-1)[0]
    )

    results = []

    for index, row in latest.iterrows():

        contributions = [
            {
                "feature": feature.replace("sensor_", "s_", 1),
                "shap": float(value),
            }
            for feature, value in zip(
                MODEL_FEATURES,
                shap_values[index],
            )
        ]

        results.append({
            "engine_id": int(row["engine_id"]),
            "base_value": base_value,
            "contributions": contributions,
        })

    return results

@app.get(
    "/api/explanations",
    response_model=list[ExplanationResponse],
)
def frontend_explanations():

    engine_ids = (
        load_test_data()["engine_id"]
        .drop_duplicates()
        .head(20)
        .tolist()
    )

    if not engine_ids:
        return []

    engines = [
        engine_readings(int(engine_id))
        for engine_id in engine_ids
    ]

    features = create_features(
        pd.concat(engines, ignore_index=True)
    )

    latest = (
        features.groupby("engine_id", sort=True)
        .tail(1)
        .copy()
    )

    if latest.empty:
        return []

    return create_explanations(latest)


def create_explanations(latest: pd.DataFrame) -> list[dict]:

    X = latest[MODEL_FEATURES]
    explainer = get_shap_explainer()
    shap_values = explainer.shap_values(X)

    if isinstance(shap_values, list):
        shap_values = shap_values[0]

    values = np.asarray(shap_values)

    if values.ndim == 1:
        values = values.reshape(1, -1)

    if values.shape != (len(latest), len(MODEL_FEATURES)):
        raise RuntimeError(
            "SHAP returned values with an unexpected shape: "
            f"{values.shape}."
        )

    base_value = float(
        np.asarray(explainer.expected_value).reshape(-1)[0]
    )

    explanations = []

    for row_index, (_, row) in enumerate(latest.iterrows()):
        contributions = [
            {
                "feature": feature.replace("sensor_", "s_", 1),
                "shap": float(value),
            }
            for feature, value in zip(MODEL_FEATURES, values[row_index])
        ]

        explanations.append({
            "engine_id": int(row["engine_id"]),
            "base_value": base_value,
            "contributions": contributions,
        })

    return explanations


# --------------------------------------------------
# CUSTOM PREDICTION ENDPOINT
# --------------------------------------------------

@app.post(
    "/api/predict",
    response_model=PredictionResponse,
    response_model_exclude_unset=True,
)
def frontend_predict(request: SensorPredictionRequest):

    if not request.sensors:
        raise HTTPException(
            status_code=400,
            detail="Sensor arrays are required."
        )

    readings = {}
    lengths = set()

    for key, values in request.sensors.items():

        column = key

        if key.startswith("s_") and key[2:].isdigit():
            column = f"sensor_{int(key[2:])}"

        if column in readings:
            raise HTTPException(
                status_code=400,
                detail=f"Duplicate sensor column: {column}",
            )

        readings[column] = values
        lengths.add(len(values))

    if len(lengths) != 1 or not lengths or next(iter(lengths)) == 0:
        raise HTTPException(
            status_code=400,
            detail="All sensor arrays must have the same non-zero length.",
        )

    missing_columns = [
        column for column in RAW_COLUMNS
        if column not in readings
    ]

    if missing_columns:
        raise HTTPException(
            status_code=400,
            detail=(
                "Prediction requires aligned arrays for all raw C-MAPSS "
                f"columns; missing: {missing_columns}"
            ),
        )

    data = pd.DataFrame(readings)

    engine_ids = data["engine_id"].to_numpy(dtype=float)

    if not np.isfinite(engine_ids).all():
        raise HTTPException(
            status_code=400,
            detail="Engine IDs must be finite integers.",
        )

    if data["engine_id"].nunique() != 1:
        raise HTTPException(
            status_code=400,
            detail="A prediction request must contain readings for one engine.",
        )

    if not np.equal(engine_ids, np.floor(engine_ids)).all():
        raise HTTPException(
            status_code=400,
            detail="Engine IDs must be integers.",
        )

    started = perf_counter()

    try:
        results = run_prediction(data)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    if not results:
        raise HTTPException(
            status_code=400,
            detail="No prediction is available for the supplied readings.",
        )

    return prediction_response(
        results[0],
        (perf_counter() - started) * 1000
    )
