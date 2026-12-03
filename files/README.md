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

## Not yet built
SHAP views, anomaly timeline, maintenance priority list, actual-vs-predicted chart, and a licensed engine photograph (the hero uses an SVG schematic; place a photo in `public/` and swap it into `Home.tsx`).
