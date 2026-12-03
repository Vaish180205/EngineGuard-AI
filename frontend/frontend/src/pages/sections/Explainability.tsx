import { useMemo } from "react";
import { api } from "../../services/api";
import { useApi } from "../../hooks/useApi";
import { AsyncPanel, Panel, Section } from "../../components/ui";
import { SENSORS } from "../../utils/cmapss";
import type { EngineSummary, Explanation } from "../../types";

const sensorOf = (f: string) => { const m = f.match(/s_?(\d+)/i); return m ? SENSORS.find(s => s.key === `s_${m[1]}`)?.symbol ?? `s_${m[1]}` : "other"; };
function Bars({ items, diverging }: { items: { label: string; value: number }[]; diverging?: boolean }) {
  const max = Math.max(...items.map(i => Math.abs(i.value)), 1e-9);
  return (<ul className="space-y-1.5">{items.map(i => { const w = Math.abs(i.value) / max * (diverging ? 50 : 100), left = diverging ? (i.value < 0 ? 50 - w : 50) : 0;
    return (<li key={i.label} className="grid grid-cols-[7rem_1fr_4rem] items-center gap-3 text-xs"><span className="truncate font-mono text-silver" title={i.label}>{i.label}</span>
      <div className="relative h-3 rounded bg-midnight">{diverging && <span className="absolute inset-y-0 left-1/2 w-px bg-silver/50"/>}
        <span className={`absolute inset-y-0 rounded transition-[width] duration-700 ${diverging && i.value >= 0 ? "bg-amber" : "bg-cyan"}`} style={{ left: `${left}%`, width: `${w}%` }}/></div>
      <span className="text-right font-mono">{i.value.toFixed(3)}</span></li>); })}</ul>);
}
export function Explainability({ engines, id }: { engines: EngineSummary[]; id: number }) {
  const one = useApi(() => api.explanation(id), [id]);
  const all = useApi(async () => { const rs = await Promise.all(engines.map(e => api.explanation(e.engine_id)));
    return { data: rs.map(r => r.data).filter(Boolean) as Explanation[], demo: rs.some(r => r.demo) }; }, [engines.length]);
  const list = all.data ?? [], e = one.data;
  const importance = useMemo(() => { const m = new Map<string, number[]>(); list.forEach(x => x.contributions.forEach(c => m.set(c.feature, [...(m.get(c.feature) ?? []), c.shap])));
    return [...m].map(([label, v]) => ({ label, value: v.reduce((a, b) => a + Math.abs(b), 0) / v.length, pts: v })).sort((a, b) => b.value - a.value).slice(0, 10); }, [list]);
  const bySensor = useMemo(() => { if (!e) return []; const m = new Map<string, number>(); e.contributions.forEach(c => m.set(sensorOf(c.feature), (m.get(sensorOf(c.feature)) ?? 0) + c.shap));
    return [...m].map(([label, value]) => ({ label, value })).sort((a, b) => Math.abs(b.value) - Math.abs(a.value)); }, [e]);
  const top = e ? [...e.contributions].sort((a, b) => Math.abs(b.shap) - Math.abs(a.shap)).slice(0, 10).map(c => ({ label: c.feature, value: c.shap })) : [];
  const lim = Math.max(...importance.flatMap(i => i.pts.map(Math.abs)), 1e-9);
  const txt = "No SHAP values returned for these engines.";
  return (<Section id="explainability" title="Explainability (SHAP)" intro={`Why the model predicts what it does. Per-engine panels show engine ${id}; change it under Engine monitoring.`}>
    <div className="grid gap-12 lg:grid-cols-2">
      <Panel title="Feature importance" note="Mean absolute SHAP value across all engines returned by the API.">
        <AsyncPanel loading={all.loading} error={all.error} onRetry={all.reload} empty={!importance.length} demo={all.demo} emptyText={txt}><Bars items={importance}/></AsyncPanel></Panel>
      <Panel title="SHAP summary plot" note="One dot per engine. Amber: positive SHAP value. Cyan: negative.">
        <AsyncPanel loading={all.loading} error={all.error} onRetry={all.reload} empty={!importance.length} demo={all.demo} emptyText={txt}>
          <svg viewBox={`0 0 400 ${importance.length * 22 + 20}`} role="img" aria-label="SHAP summary plot" className="w-full">
            <line x1="200" x2="200" y1="0" y2={importance.length * 22} stroke="#B9C5CD" strokeOpacity=".5"/>
            {importance.map((f, r) => <g key={f.label}><text x="0" y={r * 22 + 15} className="fill-silver font-mono" fontSize="9">{f.label.slice(0, 14)}</text>
              {f.pts.map((v, i) => <circle key={i} cx={200 + v / lim * 100} cy={r * 22 + 11} r="3.5" fill={v >= 0 ? "#E9A94B" : "#55D6E8"} fillOpacity=".8"><title>{`${f.label}: ${v.toFixed(3)}`}</title></circle>)}</g>)}
            <text x="200" y={importance.length * 22 + 14} textAnchor="middle" className="fill-silver font-mono" fontSize="9">SHAP value</text></svg></AsyncPanel></Panel>
      <Panel title={`Engine ${id}: individual explanation`} note={e ? `Base value ${e.base_value.toFixed(3)}. Top 10 contributions by magnitude.` : "Top contributions by magnitude."}>
        <AsyncPanel loading={one.loading} error={one.error} onRetry={one.reload} empty={!e} demo={one.demo} emptyText={`No explanation available for engine ${id}.`}><Bars items={top} diverging/></AsyncPanel></Panel>
      <Panel title="Sensor contribution" note="SHAP values summed per C-MAPSS sensor, where the feature name contains a sensor index such as s_3.">
        <AsyncPanel loading={one.loading} error={one.error} onRetry={one.reload} empty={!e} demo={one.demo} emptyText={`No explanation available for engine ${id}.`}><Bars items={bySensor} diverging/></AsyncPanel></Panel>
    </div></Section>);
}
