import { useMemo, useState } from "react";
import { Brush, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { SensorSeries } from "../types";
import { SENSORS, sensorDef } from "../utils/cmapss";
const PALETTE = ["#55D6E8", "#E9A94B", "#E56B63", "#B9C5CD"];
export function SensorChart({ series, initial }: { series: SensorSeries; initial?: string[] }) {
  const [sel, setSel] = useState<string[]>(initial?.length ? initial : ["s_3", "s_7"]), [norm, setNorm] = useState(true);
  const avail = SENSORS.filter(s => series.data[s.key]);
  const rows = useMemo(() => {
    const act = sel.filter(k => series.data[k]);
    const rng = Object.fromEntries(act.map(k => { const v = series.data[k]; return [k, [Math.min(...v), Math.max(...v)]]; }));
    return series.cycles.map((c, i) => ({ cycle: c, ...Object.fromEntries(act.map(k => { const v = series.data[k][i], [lo, hi] = rng[k]; return [k, norm ? +((v - lo) / (hi - lo || 1)).toFixed(3) : v]; })) }));
  }, [series, sel, norm]);
  const toggle = (k: string) => setSel(s => s.includes(k) ? s.filter(x => x !== k) : s.length < 4 ? [...s, k] : s);
  return (<div>
    <div className="mb-4 flex flex-wrap gap-2" role="group" aria-label="Select sensors (max 4)">
      {avail.map(s => <button key={s.key} onClick={() => toggle(s.key)} aria-pressed={sel.includes(s.key)} title={`${s.name} (${s.unit})`}
        className={`rounded border px-3 py-1 font-mono text-xs ${sel.includes(s.key) ? "border-cyan bg-cyan/15 text-cyan" : "border-steel text-silver hover:border-silver"}`}>{s.symbol}</button>)}
      <label className="ml-auto flex items-center gap-2 text-sm text-silver"><input type="checkbox" checked={norm} onChange={e => setNorm(e.target.checked)}/>Normalise (min–max)</label></div>
    <div className="h-80 w-full"><ResponsiveContainer><LineChart data={rows}>
      <CartesianGrid stroke="#344B5D" strokeDasharray="2 4"/><XAxis dataKey="cycle" stroke="#B9C5CD" fontSize={11}/><YAxis stroke="#B9C5CD" fontSize={11}/>
      <Tooltip contentStyle={{ background: "#101B29", border: "1px solid #344B5D" }} formatter={(v: number, n: string) => [`${v}${norm ? "" : " " + sensorDef(n).unit}`, sensorDef(n).symbol]}/>
      {sel.filter(k => series.data[k]).map((k, i) => <Line key={k} dataKey={k} dot={false} stroke={PALETTE[i]} strokeWidth={1.8} animationDuration={900}/>)}
      <Brush dataKey="cycle" height={22} stroke="#55D6E8" fill="#101B29"/></LineChart></ResponsiveContainer></div></div>);
}
