# EngineGuard AI – Model Evaluation Report

## 1. Project Overview

EngineGuard AI is an intelligent engine health monitoring system that uses machine learning to:

- Predict the Remaining Useful Life (RUL) of an engine.
- Detect unusual engine sensor behaviour.
- Explain which features influence RUL predictions using SHAP.

## 2. Dataset

- Dataset: NASA C-MAPSS
- Subset: FD001
- Training engines: 100
- Training observations: 20,631
- Sensors: 21
- Operating settings: 3

The dataset contains simulated turbofan engine degradation data.

## 3. Data Preprocessing and Feature Engineering

The following steps were performed:

- Loaded and named dataset columns.
- Sorted observations by engine ID and cycle.
- Checked for missing values.
- Created rolling mean, rolling standard deviation and trend features using a 3-cycle window.
- Removed incomplete rolling windows and constant features.
- Generated RUL labels for training observations.
- Split training and validation data by engine ID to avoid data leakage.

## 4. RUL Prediction Models

Four model approaches were compared:

| Model | MAE | RMSE |
|---|---:|---:|
| Random Forest | 21.55 | 29.49 |
| Random Forest without cycle | 24.90 | 34.51 |
| Linear Regression | 26.14 | 32.82 |
| XGBoost | 24.48 | 33.91 |
| Capped Random Forest | 14.43 | 19.54 |

Evaluation was performed on the 100 NASA test engines, using the final observation of each engine.

The Capped Random Forest produced the lowest MAE and RMSE in this experiment.

**Note:** The capped model was trained with RUL values limited to 125 cycles. It cannot predict values above 125.

## 5. Model Explainability

SHAP was used to understand how different features influence RUL predictions.

Important features included:

- Sensor 11 rolling mean
- Operating cycle
- Sensor 4 rolling mean
- Sensor 9 rolling mean

Permutation importance was also used to cross-check feature importance.

## 6. Anomaly Detection

Isolation Forest was used to identify unusual sensor behaviour.

A healthy-baseline approach was implemented by training the model on observations with RUL greater than 125 cycles.

The model was also validated on unseen engines.

The integrated pipeline flagged 58 out of 100 NASA test engines as having unusual sensor behaviour.

These flags indicate unusual patterns, not confirmed engine faults.

## 7. Integrated ML Pipeline

The final pipeline combines:

1. Capped Random Forest – predicts remaining useful life.
2. Isolation Forest – detects unusual sensor behaviour.

The system generates:

- Engine ID
- Predicted RUL
- Anomaly status
- Anomaly score

Combined predictions are saved in `data/processed/engine_health_results.csv`.

## 8. Limitations

- NASA C-MAPSS contains simulated data, not live aircraft telemetry.
- Anomaly detection results do not have confirmed fault labels.
- The capped RUL model cannot estimate remaining life above 125 cycles.
- The system is an experimental predictive maintenance tool, not a certified aircraft safety system.

## 9. Conclusion

EngineGuard AI demonstrates how multiple machine learning techniques can work together for predictive maintenance.

It combines RUL prediction, anomaly detection and model explainability to provide useful insights into simulated turbofan engine health.