import { useMemo, useState } from "react";
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../../services/api";
import { useApi } from "../../hooks/useApi";
import { AsyncPanel, Panel, Section, SeverityBadge } from "../../components/ui";
import { SENSORS, sensorDef } from "../../utils/cmapss";
import { severity } from "../../utils/severity";
import type { SensorSeries } from "../../types";

export function Anomalies({ id, series }: { id: number; series?: SensorSeries }) {
  const an = useApi(api.anomalies, []), [key, setKey] = useState("s_3");
  const all = an.data ?? [], mine = all.filter(a => a.engine_id === id), scores = all.map(a => a.score);
  const flagged = useMemo(() => new Map(mine.map(a => [a.cycle, a])), [mine]);
  const n = series?.cycles.length ?? 0;
  const rows = useMemo(() => series ? series.cycles.map((c, i) => { const v = series.data[key]?.[i]; return { cycle: c, value: v, anomaly: flagged.has(c) ? v : undefined }; }) : [], [series, key, flagged]);
  const status = an.loading ? "Checking" : an.error ? "Unavailable" : an.demo ? "Awaiting model" : `${all.length} flagged`;
  return (<Section id="anomalies" title="Anomaly detection" intro={`Isolation Forest results from the backend. Engine ${id} shown; severity is relative to the scores returned (see README).`}>
    <div className="mb-8 flex flex-wrap items-center gap-3 text-sm"><span className="text-silver">Isolation Forest status</span>
      <span className={`rounded-sm border px-2 py-0.5 font-mono text-xs ${an.error ? "border-coral text-coral" : an.demo || an.loading ? "border-amber text-amber" : "border-cyan text-cyan"}`}>{status}</span>
      {!an.demo && !an.error && !an.loading && <span className="text-silver">{mine.length} on this engine</span>}</div>
    <AsyncPanel loading={an.loading} error={an.error} onRetry={an.reload} empty={!all.length} demo={an.demo} emptyText="The backend reported no anomalies across the monitored engines.">
      <div className="grid gap-12 lg:grid-cols-2">
        <Panel title="Anomaly timeline" note="Each tick is an operating cycle flagged for this engine.">
          {n ? <svg viewBox="0 0 400 50" role="img" aria-label={`${mine.length} anomalous cycles`} className="w-full"><line x1="0" x2="400" y1="30" y2="30" stroke="#344B5D" strokeWidth="2"/>
            {mine.map(a => { const lv = severity(a.score, scores); return <line key={a.cycle} x1={a.cycle / n * 400} x2={a.cycle / n * 400} y1="10" y2="30" strokeWidth="2" stroke={lv === "high" ? "#E56B63" : lv === "medium" ? "#E9A94B" : "#55D6E8"}><title>{`Cycle ${a.cycle}, score ${a.score.toFixed(3)}`}</title></line>; })}
            <text x="0" y="46" className="fill-silver font-mono" fontSize="8">cycle 1</text><text x="400" y="46" textAnchor="end" className="fill-silver font-mono" fontSize="8">cycle {n}</text></svg> : <p className="text-sm text-silver">No sensor series loaded.</p>}
          {mine.length === 0 && <p className="mt-2 text-sm text-silver">No anomalies flagged for engine {id}.</p>}
          <ul className="mt-4 max-h-48 space-y-1 overflow-auto text-sm">{[...mine].sort((a, b) => b.score - a.score).map(a => <li key={a.cycle} className="flex items-center gap-3"><SeverityBadge level={severity(a.score, scores)}/><span className="font-mono">cycle {a.cycle}</span><span className="text-silver">score {a.score.toFixed(3)}{a.sensors?.length ? ` · ${a.sensors.join(", ")}` : ""}</span></li>)}</ul></Panel>
        <Panel title="Normal vs anomalous observations" note="Cyan line: sensor readings. Coral points: cycles flagged anomalous.">
          <label className="mb-3 block text-sm text-silver">Sensor <select value={key} onChange={e => setKey(e.target.value)} className="ml-2 rounded border border-steel bg-midnight px-2 py-1 text-ivory">{SENSORS.filter(s => series?.data[s.key]).map(s => <option key={s.key} value={s.key}>{s.symbol}</option>)}</select></label>
          <div className="h-64"><ResponsiveContainer><LineChart data={rows}><CartesianGrid stroke="#344B5D" strokeDasharray="2 4"/><XAxis dataKey="cycle" stroke="#B9C5CD" fontSize={11}/><YAxis stroke="#B9C5CD" fontSize={11} domain={["auto", "auto"]}/>
            <Tooltip contentStyle={{ background: "#101B29", border: "1px solid #344B5D" }}/>
            <Line dataKey="value" name={sensorDef(key).symbol} stroke="#55D6E8" dot={false} strokeWidth={1.5}/>
            <Line dataKey="anomaly" name="Anomalous" stroke="none" dot={{ r: 4, fill: "#E56B63", stroke: "none" }} isAnimationActive={false} connectNulls={false}/></LineChart></ResponsiveContainer></div></Panel>
      </div></AsyncPanel></Section>);
}
