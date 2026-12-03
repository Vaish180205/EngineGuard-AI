import { lazy, ReactNode, Suspense, useState } from "react";
import { useReducedMotion } from "framer-motion";
import { Pause, Play, RotateCcw, X } from "lucide-react";
import { Boundary, webglOk } from "../../components/hero3d/Hero3D";
import { PARTS, PartId } from "../../components/hero3d/parts";
import { DemoBadge, Scanning } from "../../components/ui";
import { SensorChart } from "../../components/SensorChart";
import { SENSORS } from "../../utils/cmapss";
import type { EngineSummary, Health, Prediction, SensorSeries } from "../../types";
const EngineScene = lazy(() => import("../../components/hero3d/EngineScene"));
interface S<T> { data?: T; demo?: boolean; error?: string; loading: boolean; reload: () => void }
const glass = "rounded border border-cyan/25 bg-midnight/70 backdrop-blur-sm";
const btn = "inline-flex items-center gap-1.5 rounded border border-cyan/40 bg-midnight/70 px-3 py-1.5 text-xs hover:border-cyan hover:text-cyan";
const HC: Record<Health, string> = { healthy: "#55D6E8", watch: "#E9A94B", critical: "#E56B63" };
const spark = (v: number[]) => { const lo = Math.min(...v), hi = Math.max(...v), st = Math.ceil(v.length / 60); return v.filter((_, i) => i % st === 0).map((x, i, a) => `${(i / Math.max(a.length - 1, 1)) * 100},${22 - ((x - lo) / (hi - lo || 1)) * 20}`).join(" "); };
const Err = ({ children, onRetry }: { children: ReactNode; onRetry?: () => void }) => (<div role="alert" className="mb-4 rounded border border-coral/60 bg-coral/10 p-4 text-sm"><span className="font-medium text-coral">Request failed. </span><span className="text-silver">{children}</span>
  {onRetry && <button onClick={onRetry} className="ml-3 rounded border border-coral px-2 py-0.5 text-coral hover:bg-coral/10">Retry</button>}</div>);

export function Monitoring({ engines, sensors, pred, id, setId }: { engines: S<EngineSummary[]>; sensors: S<SensorSeries>; pred: S<Prediction | null>; id: number; setId: (n: number) => void }) {
  const reduce = !!useReducedMotion(), ok = webglOk();
  const [sel, setSel] = useState<PartId | null>(null), [auto, setAuto] = useState(true), [reset, setReset] = useState(0);
  const part = PARTS.find(x => x.id === sel), series = sensors.data, p = pred.data;
  const cycles = engines.data?.find(e => e.engine_id === id)?.cycles, latest = (k: string) => { const v = series?.data[k]; return v ? v[v.length - 1] : null; };
  const rows: [string, ReactNode][] = [["Engine ID", id], ["Cycles observed", cycles ?? (engines.error ? "–" : "…")], ["Predicted RUL", p ? `${p.predicted_rul} cycles` : "Awaiting model"],
    ["Health classification", p ? <span className="inline-flex items-center gap-2 capitalize"><span className="h-2 w-2 rounded-full" style={{ background: HC[p.health] }}/>{p.health}</span> : "Awaiting model"],
    ["Prediction latency", p?.latency_ms != null ? `${p.latency_ms} ms` : "Awaiting model"], ["Prediction time", p?.timestamp ?? "Awaiting model"]];
  const cards = SENSORS.filter(s => series?.data[s.key]).map(s => ({ s, part: PARTS.find(x => x.channels.includes(s.key)) })).sort((a, b) => Number(b.part?.id === sel) - Number(a.part?.id === sel));
  return (<section id="monitoring" className="relative border-t border-steel/60 bg-charcoal">
    <div className="blueprint pointer-events-none absolute inset-0 opacity-30" aria-hidden/>
    <div className="relative mx-auto max-w-7xl px-5 py-20 md:px-8">
      <div className="flex flex-wrap items-end justify-between gap-4"><div><h2 className="font-display text-3xl md:text-4xl">Engine monitoring</h2>
        <p className="mt-3 max-w-2xl text-silver">Hover a marker for its dataset channels, click a module to inspect its readings.</p></div>
        <div className="flex items-center gap-3">{(engines.demo || sensors.demo) && <DemoBadge/>}
          <label className="text-sm text-silver">Engine <select value={id} onChange={e => setId(+e.target.value)} className="ml-2 rounded border border-cyan/30 bg-midnight px-3 py-1.5 text-ivory">{(engines.data ?? []).map(e => <option key={e.engine_id} value={e.engine_id}>{e.engine_id}</option>)}</select></label></div></div>
      {(engines.error || sensors.error || pred.error) && <div role="alert" className="mt-8 rounded border border-coral/60 bg-coral/10 p-4 text-sm"><div className="flex flex-wrap items-center justify-between gap-3"><p className="font-medium text-coral">Some requests failed</p>
        <button onClick={() => { engines.reload(); sensors.reload(); pred.reload(); }} className="rounded border border-coral px-3 py-1 text-coral hover:bg-coral/10">Retry all</button></div>
        <ul className="mt-2 space-y-1 text-silver">{engines.error && <li>Engines: {engines.error}. Check VITE_API_BASE_URL or set VITE_USE_MOCK=true.</li>}{sensors.error && <li>Sensors: {sensors.error}</li>}{pred.error && <li>Prediction: {pred.error}</li>}</ul></div>}
      <div className="mt-8"/>
      <div className="grid gap-4 xl:grid-cols-[1fr_20rem]">
        <div className={`${glass} relative h-[460px] overflow-hidden sm:h-[560px] xl:h-[640px]`}>
          {ok ? <Boundary fallback={<p className="p-6 text-sm text-silver">The 3D view failed to start. Sensor readings below still work.</p>}>
            <Suspense fallback={<div className="grid h-full place-items-center"><Scanning label="Loading 3D engine"/></div>}>
              <EngineScene detail selected={sel} onSelect={setSel} reduce={reduce} autoRotate={auto && !reduce && !sel} resetKey={reset}/></Suspense></Boundary>
            : <p className="p-6 text-sm text-silver">WebGL is unavailable in this browser, so the 3D engine cannot be shown. Sensor readings below still work.</p>}
          <span className="pointer-events-none absolute left-3 top-3 rounded-sm border border-cyan/30 px-2 py-0.5 font-mono text-[10px] text-silver">PROCEDURAL 3D MODEL · CONCEPTUAL</span>
          {part && <div role="status" className="absolute right-3 top-3 w-64 max-w-[85%] rounded border border-cyan/30 bg-midnight/85 p-4 backdrop-blur-sm">
            <div className="flex items-start justify-between"><h3 className="font-display text-xl">{part.name}</h3><button aria-label="Clear selection" onClick={() => setSel(null)} className="text-silver hover:text-cyan"><X size={16}/></button></div>
            <p className="mt-1 text-xs text-silver">{part.desc}</p>
            <ul className="mt-3 space-y-1 font-mono text-xs">{part.channels.length ? part.channels.map(k => { const d = SENSORS.find(s => s.key === k)!, v = latest(k); return <li key={k} className="flex justify-between"><span>{d.symbol}</span><span className="text-silver">{v != null ? `${v} ${d.unit}` : "–"}</span></li>; }) : <li className="text-silver">No documented channel</li>}</ul>
            {sensors.demo && <div className="mt-2"><DemoBadge/></div>}<p className="mt-2 font-mono text-[10px] text-amber">Conceptual module. Not a documented sensor location.</p></div>}
          <div className="absolute bottom-3 left-3 flex gap-2"><button className={btn} onClick={() => { setSel(null); setReset(r => r + 1); }}><RotateCcw size={13}/>Reset view</button>
            <button className={btn} aria-pressed={auto} onClick={() => setAuto(a => !a)}>{auto ? <Pause size={13}/> : <Play size={13}/>}Auto-rotate</button></div>
          <p className="pointer-events-none absolute bottom-4 right-3 hidden font-mono text-[11px] text-silver sm:block">Drag to rotate · scroll to zoom</p></div>
        <aside className={`${glass} p-5`} aria-label="Engine telemetry"><h3 className="font-display text-xl">Telemetry</h3>
          <dl className="mt-4 space-y-3 text-sm">{rows.map(([k, v]) => <div key={k} className="flex justify-between gap-4 border-b border-steel/70 pb-2"><dt className="text-silver">{k}</dt><dd className="text-right font-mono">{v}</dd></div>)}</dl>
          {!p && !pred.loading && <p className="mt-4 text-xs text-silver">Prediction fields stay as placeholders until the backend returns real model output. Latency is a backend-supplied field.</p>}</aside></div>
      <div className="mt-4 grid gap-4 lg:grid-cols-[2fr_1fr]">
        <div className={`${glass} p-5`}><div className="flex items-center justify-between"><h3 className="font-display text-xl">Sensor readings and trends</h3>{sensors.demo && <DemoBadge/>}</div>
          {sensors.loading ? <div className="py-6"><Scanning label="Loading sensors"/></div> : <ul className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-3">{cards.map(({ s, part: pt }) => (
            <li key={s.key}><button onClick={() => pt && setSel(pt.id)} disabled={!pt} className={`w-full rounded border p-3 text-left ${pt && pt.id === sel ? "border-amber bg-amber/10" : "border-steel/70 hover:border-cyan/60"}`}>
              <div className="flex justify-between font-mono text-xs"><span className="text-cyan">{s.symbol}</span><span>{latest(s.key)} <span className="text-silver">{s.unit}</span></span></div>
              <p className="truncate text-[11px] text-silver" title={s.name}>{s.name}</p>
              <svg viewBox="0 0 100 24" preserveAspectRatio="none" className="mt-1 h-6 w-full" aria-hidden><polyline points={spark(series!.data[s.key])} fill="none" stroke={s.group === "Temperature" ? "#E9A94B" : "#55D6E8"} strokeWidth="1.5" vectorEffect="non-scaling-stroke"/></svg></button></li>))}</ul>}</div>
        <div className={`${glass} p-5`}><h3 className="font-display text-xl">Component health</h3>
          <ul className="mt-4 space-y-2 text-sm">{PARTS.map(x => <li key={x.id} className="flex items-center justify-between border-b border-steel/70 pb-2"><span>{x.name}</span><span className="font-mono text-xs text-silver">Not assessed</span></li>)}</ul>
          <p className="mt-3 text-xs text-silver">Awaiting model. The API contract has no per-component health output yet, so none is shown.</p></div></div>
      {series && <div className={`${glass} mt-4 p-5`}><h3 className="mb-4 font-display text-xl">Monitoring chart{part?.channels.length ? `: ${part.name} channels` : ""}</h3>
        <SensorChart key={sel ?? "all"} series={series} initial={part?.channels.slice(0, 4)}/></div>}
    </div></section>);
}
