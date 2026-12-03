import type { Anomaly, EvalPoint, EngineSummary, Explanation, ModelMetric, Prediction, Result, SensorSeries } from "../types";
import { mockEngines, mockSensors } from "./mock";
export const BASE_URL: string = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";
export const USE_MOCK = import.meta.env.VITE_USE_MOCK === "true";
// All endpoint paths live here.
export const ENDPOINTS = {
  health: "/api/health", engines: "/api/engines", anomalies: "/api/anomalies", evaluation: (id: number) => `/api/engines/${id}/evaluation`, metrics: "/api/models/metrics", predict: "/api/predict",
  sensors: (id: number) => `/api/engines/${id}/sensors`, prediction: (id: number) => `/api/engines/${id}/prediction`, explanation: (id: number) => `/api/engines/${id}/explanation`,
};
async function get<T>(path: string, mock: () => T): Promise<Result<T>> {
  if (USE_MOCK) return { data: mock(), demo: true };
  const res = await fetch(BASE_URL + path);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText} (${path})`);
  return { data: await res.json(), demo: false };
}
export const api = {
  health: () => get<{ status: string }>(ENDPOINTS.health, () => ({ status: "demo" })),
  engines: () => get<EngineSummary[]>(ENDPOINTS.engines, mockEngines),
  sensors: (id: number) => get<SensorSeries>(ENDPOINTS.sensors(id), () => mockSensors(id)),
  // Mock mode returns null: no fake RUL is ever shown as a prediction.
  prediction: (id: number) => get<Prediction | null>(ENDPOINTS.prediction(id), () => null),
  metrics: () => get<ModelMetric[]>(ENDPOINTS.metrics, () => ["Linear Regression","Random Forest","XGBoost","LightGBM","LSTM"].map(model => ({ model, mae: null, rmse: null, nasa_score: null }))),
  explanation: (id: number) => get<Explanation | null>(ENDPOINTS.explanation(id), () => null),
  anomalies: () => get<Anomaly[]>(ENDPOINTS.anomalies, () => []),
  evaluation: (id: number) => get<EvalPoint[]>(ENDPOINTS.evaluation(id), () => []),
  predict: async (sensors: Record<string, number[]>): Promise<Prediction> => {
    const res = await fetch(BASE_URL + ENDPOINTS.predict, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ sensors }) });
    if (!res.ok) throw new Error(`Predict failed: ${res.status}`);
    return res.json();
  },
};
