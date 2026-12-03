# EngineGuard AI – Frontend

React + Vite + TypeScript + Tailwind + Framer Motion + Recharts. Lives in `frontend/`; existing ML/backend files are untouched.

## Run
```bash
cd frontend
npm install
cp .env.example .env
npm run dev        # http://localhost:5173
```

## Configuration (`.env`)
- `VITE_API_BASE_URL`: FastAPI base URL (default `http://localhost:8000`).
- `VITE_USE_MOCK`: `true` shows clearly labelled **DEMO DATA** (synthetic sensor curves only). `false` calls the real API.

Endpoint paths are centralised in `src/services/api.ts` (`ENDPOINTS`).

## Data honesty
- Mock mode never produces RUL predictions, metrics, SHAP values or anomalies; those panels show "Awaiting model" / "Not evaluated".
- Sensor names and units follow the C-MAPSS documentation (`src/utils/cmapss.ts`). The engine schematic is conceptual; no sensor-to-location mapping is claimed.

## Expected API shapes
See `src/types/index.ts`. Sensors: `{engine_id, cycles: number[], data: {s_2: number[], ...}}`. Predictions: `{engine_id, predicted_rul, lower?, upper?, model, health, timestamp}`. The backend must enable CORS for the Vite origin.

## Status

## Extended API contract (additions, all optional on the backend side)
- `GET /api/engines/{id}/evaluation` → `EvalPoint[]` = `{cycle, actual_rul, predicted_rul}` for labelled samples (drives Actual vs predicted).
- `Prediction.degradation_trend?`: `"stable" | "slowing" | "accelerating"`. Shown in the maintenance table; "Not reported" if absent.
- `GET /api/anomalies` → `Anomaly[]` `{engine_id, cycle, score, sensors?}`. Severity is the client-side tercile of returned scores, assuming higher = more anomalous. Convert Isolation Forest `score_samples` (lower = more anomalous) before returning.
- `GET /api/engines/{id}/explanation` → `{engine_id, base_value, contributions: [{feature, shap}]}`. Feature names containing `s_<n>` are grouped by sensor. Summary plot and importance call this endpoint for every engine.
- Maintenance priority is a client-side ordering by lowest predicted RUL; risk comes from `Prediction.health`.
- Hero photo: place a licensed image at `public/engine-hero.jpg`; the schematic fallback shows automatically if it is missing.

## 3D hero (React Three Fiber)
- `src/components/hero3d/`: `EngineScene.tsx` (procedural turbofan: fan, 5 compressor stages, combustor, 3 turbine stages, exhaust, scan beam, rings, airflow particles), `Hero3D.tsx` (UI, WebGL check, lazy loading), `parts.ts` (component descriptions).
- Everything is generated in code; no 3D model files or external assets are loaded. The engine and airflow are illustrative, not simulated physics, and component markers are not documented C-MAPSS sensor positions.
- Interaction: drag to rotate, scroll to zoom, hover to highlight, click to select (camera glides to the module), Reset view, Auto-rotate toggle.
- Fallback: if WebGL is unavailable or the scene throws, the previous photo + overlay hero (`HeroVisual.tsx`) is shown. `prefers-reduced-motion` disables blade spin, particles, beam, pulses and auto-rotate, and makes camera moves instant.
- Hero HUD values: telemetry and sensor activity use synthetic data labelled DEMO DATA; health, RUL trend and anomaly status stay placeholders until the API returns real predictions.

## Engine Monitoring (3D)
Reuses the Overview's `EngineScene` (same model and materials) with `detail` enabled: hovering a marker lists its C-MAPSS channels, clicking a module shows its latest readings. New optional field `Prediction.latency_ms` (backend-measured inference latency) feeds "Prediction latency"; it reads "Awaiting model" when absent. Component health has no API output yet and is shown as "Not assessed".
