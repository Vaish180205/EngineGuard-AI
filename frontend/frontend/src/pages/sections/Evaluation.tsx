import { Bar, BarChart, CartesianGrid, Cell, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../../services/api";
import { useApi } from "../../hooks/useApi";
import { AsyncPanel, Panel, Section } from "../../components/ui";
import type { ModelMetric } from "../../types";

const tip = { contentStyle: { background: "#101B29", border: "1px solid #344B5D" } };
const METRICS: ["mae" | "rmse" | "nasa_score", string][] = [["mae", "MAE (cycles)"], ["rmse", "RMSE (cycles)"], ["nasa_score", "NASA score"]];
export function ModelComparison() {
  const m = useApi(api.metrics, []), data = m.data ?? [];
  return (<Section id="models" title="Model intelligence" intro="Measured evaluation metrics. Lower is better for all three. The best model is highlighted only when at least two models have been evaluated.">
    <AsyncPanel loading={m.loading} error={m.error} onRetry={m.reload} empty={!data.some(d => d.mae != null || d.rmse != null || d.nasa_score != null)} demo={m.demo} emptyText="No evaluation metrics returned yet.">
      <div className="grid gap-8 lg:grid-cols-3">{METRICS.map(([k, label]) => { const rows = data.filter((d: ModelMetric) => d[k] != null).map(d => ({ model: d.model, value: d[k] as number }));
        const best = rows.length > 1 ? Math.min(...rows.map(r => r.value)) : null, missing = data.filter(d => d[k] == null).map(d => d.model);
        return (<Panel key={k} title={label} note={missing.length ? `Not evaluated: ${missing.join(", ")}` : undefined}>
          {rows.length ? <div className="h-56"><ResponsiveContainer><BarChart data={rows} layout="vertical" margin={{ left: 10 }}><CartesianGrid stroke="#344B5D" strokeDasharray="2 4"/><XAxis type="number" stroke="#B9C5CD" fontSize={11}/><YAxis type="category" dataKey="model" width={100} stroke="#B9C5CD" fontSize={11}/><Tooltip {...tip}/>
            <Bar dataKey="value" animationDuration={900}>{rows.map(r => <Cell key={r.model} fill={r.value === best ? "#E9A94B" : "#55D6E8"}/>)}</Bar></BarChart></ResponsiveContainer></div> : <p className="text-sm text-silver">Not evaluated.</p>}
          {best != null && <p className="mt-2 text-xs text-amber">Best: {rows.find(r => r.value === best)!.model}</p>}</Panel>); })}</div></AsyncPanel></Section>);
}
export function ActualVsPredicted({ id }: { id: number }) {
  const q = useApi(() => api.evaluation(id), [id]), pts = q.data ?? [];
  const rows = pts.map(p => ({ cycle: p.cycle, actual: p.actual_rul, predicted: p.predicted_rul, residual: +(p.predicted_rul - p.actual_rul).toFixed(2) }));
  return (<Section id="evaluation" title="Actual vs predicted RUL" intro={`Labelled evaluation samples for engine ${id}. Residual = predicted minus actual; points above zero are over-estimates.`}>
    <AsyncPanel loading={q.loading} error={q.error} onRetry={q.reload} empty={!rows.length} demo={q.demo} emptyText={`No labelled evaluation samples for engine ${id}.`}>
      <div className="grid gap-10 lg:grid-cols-2">
        <Panel title="RUL curves"><div className="h-72"><ResponsiveContainer><LineChart data={rows}><CartesianGrid stroke="#344B5D" strokeDasharray="2 4"/><XAxis dataKey="cycle" stroke="#B9C5CD" fontSize={11}/><YAxis stroke="#B9C5CD" fontSize={11}/><Tooltip {...tip}/><Legend/>
          <Line dataKey="actual" name="Actual RUL" stroke="#B9C5CD" dot={false} strokeWidth={2}/><Line dataKey="predicted" name="Predicted RUL" stroke="#55D6E8" dot={false} strokeWidth={2}/></LineChart></ResponsiveContainer></div></Panel>
        <Panel title="Residuals"><div className="h-72"><ResponsiveContainer><BarChart data={rows}><CartesianGrid stroke="#344B5D" strokeDasharray="2 4"/><XAxis dataKey="cycle" stroke="#B9C5CD" fontSize={11}/><YAxis stroke="#B9C5CD" fontSize={11}/><Tooltip {...tip}/>
          <Bar dataKey="residual" name="Residual (cycles)">{rows.map(r => <Cell key={r.cycle} fill={r.residual > 0 ? "#E9A94B" : "#55D6E8"}/>)}</Bar></BarChart></ResponsiveContainer></div></Panel></div></AsyncPanel></Section>);
}
