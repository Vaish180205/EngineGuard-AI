import { api, BASE_URL } from "../services/api";
import { useApi } from "../hooks/useApi";
import { SENSORS, sensorDef } from "../utils/cmapss";
import { DemoBadge } from "./ui";
const card = "rounded border border-cyan/25 bg-midnight/70 p-4 backdrop-blur-sm";
const HC = { healthy: "#55D6E8", watch: "#E9A94B", critical: "#E56B63" } as const;
// Shows live API data when connected, labelled demo sensors in mock mode, and placeholders for anything a model must supply.
export function HeroPanels() {
  const health = useApi(api.health, []), sens = useApi(() => api.sensors(1), []), pred = useApi(() => api.prediction(1), []), ev = useApi(() => api.evaluation(1), []);
  const p = pred.data, pts = ev.data ?? [];
  // Recent activity = coefficient of variation over the last 20 cycles, scaled so the busiest channel is 100%.
  const cv = (v: number[]) => { const w = v.slice(-20), m = w.reduce((x, y) => x + y, 0) / w.length; return Math.sqrt(w.reduce((x, y) => x + (y - m) ** 2, 0) / w.length) / (Math.abs(m) || 1); };
  const raw = SENSORS.filter(s => sens.data?.data[s.key]).slice(0, 8).map(s => ({ s, c: cv(sens.data!.data[s.key]) })), top = Math.max(...raw.map(r => r.c), 1e-9);
  const bars = raw.map(r => ({ s: r.s, f: r.c / top }));
  const max = Math.max(...pts.map(x => x.predicted_rul), 1);
  const line = pts.map((x, i) => `${(i / Math.max(pts.length - 1, 1)) * 120},${58 - (x.predicted_rul / max) * 54}`).join(" ");
  const st = health.error ? ["Offline", "#E56B63"] : health.loading ? ["Checking", "#E9A94B"] : health.demo ? ["Demo mode", "#E9A94B"] : ["Online", "#55D6E8"];
  return (<div className="relative z-10 mx-auto grid w-full max-w-7xl gap-4 px-5 pb-10 sm:grid-cols-2 md:px-8 xl:absolute xl:right-8 xl:top-24 xl:w-64 xl:grid-cols-1 xl:p-0 xl:pb-0">
    <section className={card} aria-label="Engine health indicator"><h3 className="text-sm text-silver">Engine health, engine 1</h3>
      <div className="mt-2 flex items-center gap-4"><svg viewBox="0 0 80 80" className="h-16 w-16" role="img" aria-label={p ? `Health ${p.health}` : "Awaiting model"}>
        <circle cx="40" cy="40" r="32" fill="none" stroke="#344B5D" strokeWidth="6" strokeDasharray={p ? undefined : "4 5"}/>{p && <circle cx="40" cy="40" r="32" fill="none" stroke={HC[p.health]} strokeWidth="6"/>}
        <text x="40" y="45" textAnchor="middle" fill="#F2F0E9" fontSize={p ? 15 : 20} className="font-display">{p ? p.predicted_rul : "–"}</text></svg>
        <div className="text-sm">{p ? <><p className="capitalize">{p.health}</p><p className="text-xs text-silver">RUL, cycles</p></> : <><p>Awaiting model</p><span className="mt-1 inline-block rounded-sm border border-amber/60 px-1.5 font-mono text-[10px] text-amber">PLACEHOLDER</span></>}</div></div></section>
    <section className={card} aria-label="Sensor activity"><div className="flex items-center justify-between"><h3 className="text-sm text-silver">Sensor activity</h3>{sens.demo && <DemoBadge/>}</div>
      <div className="mt-3 flex h-14 items-end gap-1.5" role="img" aria-label="Recent variability per sensor channel">{bars.length ? bars.map(b => <div key={b.s.key} title={`${b.s.symbol}: ${(b.f * 100).toFixed(0)}% of busiest channel`} className="flex-1 rounded-sm bg-cyan/80 transition-[height] duration-700" style={{ height: `${Math.max(b.f * 100, 6)}%` }}/>) : <span className="text-xs text-silver">{sens.error ?? "Loading…"}</span>}</div>
      <p className="mt-2 text-[11px] text-silver">Recent variability per channel (last 20 cycles), relative to the busiest.</p></section>
    <section className={card} aria-label="RUL trend"><h3 className="text-sm text-silver">RUL trend</h3>
      <svg viewBox="0 0 120 64" className="mt-2 w-full"><line x1="0" y1="60" x2="120" y2="60" stroke="#344B5D"/><line x1="0" y1="2" x2="0" y2="60" stroke="#344B5D"/>
        {pts.length ? <polyline points={line} fill="none" stroke="#55D6E8" strokeWidth="1.5"/> : <line x1="4" y1="8" x2="116" y2="54" stroke="#B9C5CD" strokeDasharray="3 4" strokeOpacity=".5"/>}</svg>
      <p className="text-[11px] text-silver">{pts.length ? "Model predictions, engine 1" : "Awaiting model. Dashed line is a placeholder."}</p></section>
    <section className={card} aria-label="System status"><div className="flex items-center justify-between"><h3 className="text-sm text-silver">System status</h3><span className="flex items-center gap-1.5 font-mono text-xs" style={{ color: st[1] }}><span className="h-2 w-2 rounded-full" style={{ background: st[1] }}/>{st[0]}</span></div>
      <p className="mt-2 break-all font-mono text-[11px] text-silver">{health.demo ? "Mock data, no backend call" : BASE_URL}</p></section></div>);
}

const spark = (v: number[]) => { const lo = Math.min(...v), hi = Math.max(...v); return v.filter((_, i) => i % Math.ceil(v.length / 60) === 0).map((x, i, a) => `${(i / Math.max(a.length - 1, 1)) * 100},${22 - ((x - lo) / (hi - lo || 1)) * 20}`).join(" "); };
export function HeroTelemetry() {
  const sens = useApi(() => api.sensors(1), []), an = useApi(api.anomalies, []);
  const n = an.data?.filter(a => a.engine_id === 1).length ?? 0;
  const status = an.error ? ["Unavailable", "#E56B63"] : an.loading ? ["Checking", "#E9A94B"] : an.demo ? ["Awaiting model", "#E9A94B"] : n ? [`${n} flagged`, "#E56B63"] : ["None flagged", "#55D6E8"];
  return (<div className="mt-10 grid max-w-xl gap-4 sm:grid-cols-2">
    <section className={card} aria-label="Temperature and pressure telemetry"><div className="flex items-center justify-between"><h3 className="text-sm text-silver">Telemetry, engine 1</h3>{sens.demo && <DemoBadge/>}</div>
      {(["s_3", "s_7"] as const).map(k => { const v = sens.data?.data[k], d = sensorDef(k); return (<div key={k} className="mt-2"><div className="flex justify-between font-mono text-xs"><span>{d.symbol}</span><span className="text-silver">{v ? `${v[v.length - 1]} ${d.unit}` : "…"}</span></div>
        {v && <svg viewBox="0 0 100 24" className="h-6 w-full" preserveAspectRatio="none" aria-hidden><polyline points={spark(v)} fill="none" stroke={k === "s_3" ? "#E9A94B" : "#55D6E8"} strokeWidth="1.5" vectorEffect="non-scaling-stroke"/></svg>}</div>); })}</section>
    <section className={card} aria-label="Anomaly detection status"><h3 className="text-sm text-silver">Anomaly detection</h3>
      <p className="mt-3 flex items-center gap-2 font-mono text-sm" style={{ color: status[1] }}><span className="h-2 w-2 rounded-full" style={{ background: status[1] }}/>{status[0]}</p>
      <p className="mt-2 text-[11px] text-silver">Isolation Forest results, once the backend supplies them.</p><a href="#anomalies" className="mt-2 inline-block text-xs text-cyan hover:underline">Open anomalies</a></section></div>);
}
