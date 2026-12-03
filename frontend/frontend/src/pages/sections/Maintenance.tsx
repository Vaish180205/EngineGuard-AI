import { ArrowRight, Minus, TrendingDown, TrendingUp } from "lucide-react";
import { api } from "../../services/api";
import { useApi } from "../../hooks/useApi";
import { AsyncPanel, Section, SeverityBadge } from "../../components/ui";
import type { EngineSummary, Health, Prediction } from "../../types";

const RISK: Record<Health, ["low" | "medium" | "high", string]> = { healthy: ["low", "Low risk"], watch: ["medium", "Elevated risk"], critical: ["high", "High risk"] };
const TREND = { stable: [Minus, "Stable"], slowing: [TrendingDown, "Slowing"], accelerating: [TrendingUp, "Accelerating"] } as const;
export function Maintenance({ engines, onSelect }: { engines: EngineSummary[]; onSelect: (id: number) => void }) {
  const q = useApi(async () => { const rs = await Promise.all(engines.map(e => api.prediction(e.engine_id)));
    return { data: engines.map((e, i) => ({ e, p: rs[i].data as Prediction | null })), demo: rs.some(r => r.demo) }; }, [engines.length]);
  const rows = [...(q.data ?? [])].sort((a, b) => (a.p?.predicted_rul ?? Infinity) - (b.p?.predicted_rul ?? Infinity));
  const none = rows.length > 0 && rows.every(r => !r.p);
  return (<Section id="maintenance" title="Maintenance intelligence" intro="Engines ordered by lowest predicted RUL first.">
    <p role="note" className="mb-6 rounded border border-amber/60 bg-amber/10 p-4 text-sm text-amber">Experimental decision support. These outputs are not certified aviation maintenance instructions.</p>
    {none && <p className="mb-4 text-sm text-silver">Awaiting model predictions. Risk, RUL and trend fill in when the prediction endpoint responds.</p>}
    <AsyncPanel loading={q.loading} error={q.error} onRetry={q.reload} empty={!rows.length} demo={q.demo} emptyText="No engines were returned by the API.">
      <div className="relative overflow-x-auto"><table className="w-full min-w-[640px] text-left text-sm"><thead className="text-silver"><tr><th className="py-2">Priority</th><th>Engine</th><th>Predicted RUL</th><th>Risk</th><th>Degradation trend</th><th><span className="sr-only">Action</span></th></tr></thead>
        <tbody>{rows.map(({ e, p }, i) => { const T = p?.degradation_trend ? TREND[p.degradation_trend] : null, Icon = T?.[0];
          return (<tr key={e.engine_id} className="border-t border-steel"><td className="py-3 font-mono">{p ? i + 1 : "–"}</td><td>Engine {e.engine_id}</td>
            <td className="font-mono">{p ? `${p.predicted_rul} cycles` : "Awaiting model"}</td>
            <td>{p ? <SeverityBadge level={RISK[p.health][0]} label={RISK[p.health][1]}/> : <span className="text-silver">Not assessed</span>}</td>
            <td>{T ? <span className="inline-flex items-center gap-1">{Icon && <Icon size={14}/>}{T[1]}</span> : <span className="text-silver">Not reported</span>}</td>
            <td><a href="#analytics" onClick={() => onSelect(e.engine_id)} className="inline-flex items-center gap-1 text-cyan hover:underline">View sensors<ArrowRight size={14}/></a></td></tr>); })}</tbody></table></div></AsyncPanel></Section>);
}
