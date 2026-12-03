export interface EngineSummary { engine_id: number; cycles: number }
export interface SensorSeries { engine_id: number; cycles: number[]; data: Record<string, number[]>; simulated?: boolean }
export type Health = "healthy" | "watch" | "critical";
export interface Prediction { engine_id: number; predicted_rul: number; lower?: number; upper?: number; model: string; health: Health; timestamp: string; latency_ms?: number; degradation_trend?: "stable" | "slowing" | "accelerating" }
export interface ModelMetric { model: string; mae: number | null; rmse: number | null; nasa_score: number | null }
export interface Explanation { engine_id: number; base_value: number; contributions: { feature: string; shap: number }[] }
export interface Anomaly { engine_id: number; cycle: number; score: number; sensors?: string[] }
export interface Result<T> { data: T; demo: boolean }
export interface SensorDef { key: string; symbol: string; name: string; unit: string; group: "Temperature" | "Pressure" | "Speed" | "Other" }
export interface EvalPoint { cycle: number; actual_rul: number; predicted_rul: number }
