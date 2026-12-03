import { useState } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { api } from "../services/api";
import { useApi } from "../hooks/useApi";
import { Counter, DemoBadge, Empty, Scanning, Section } from "../components/ui";
import { EngineSchematic } from "../components/EngineSchematic";
import { RulGauge } from "../components/RulGauge";
import { SensorChart } from "../components/SensorChart";

export default function Home() {
  const [id, setId] = useState(1), reduce = useReducedMotion();
  const engines = useApi(api.engines, []), sensors = useApi(() => api.sensors(id), [id]);
  const pred = useApi(() => api.prediction(id), [id]), metrics = useApi(api.metrics, []);
  const cycles = engines.data?.find(e => e.engine_id === id)?.cycles;
  const p = pred.data;
  return (<main>
    <section id="overview" className="blueprint relative flex min-h-screen items-center overflow-hidden pt-16">
      <div className="mx-auto grid max-w-7xl items-center gap-10 px-5 md:grid-cols-2 md:px-8">
        <motion.div initial={reduce ? false : { opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: .8 }}>
          <h1 className="font-display text-5xl leading-tight md:text-7xl">Predict failure. Preserve performance.</h1>
          <p className="mt-5 max-w-lg text-lg text-silver">Intelligent engine health monitoring and remaining useful life prediction powered by machine learning.</p>
          <div className="mt-8 flex flex-wrap gap-3">
            <a href="#monitoring" className="rounded bg-cyan px-5 py-3 font-medium text-midnight">Explore engine intelligence</a>
            <a href="#analytics" className="rounded border border-silver px-5 py-3">View monitoring system</a></div>
          <dl className="mt-12 flex gap-10 font-display text-4xl">
            {([[21, "sensor channels"], [3, "operational settings"], [4, "C-MAPSS subsets"]] as [number, string][]).map(([n, l]) => <div key={l}><dt className="text-cyan"><Counter to={n}/></dt><dd className="font-sans text-sm text-silver">{l}</dd></div>)}</dl></motion.div>
        <div className="relative"><EngineSchematic compact/></div></div></section>

    <Section id="monitoring" title="Engine monitoring" intro="Select an engine, then click a marker to see how a conceptual component relates to dataset channels.">
      <div className="mb-6 flex flex-wrap items-center gap-3">{engines.demo && <DemoBadge/>}
        <label className="text-sm text-silver">Engine <select value={id} onChange={e => setId(+e.target.value)} className="ml-2 rounded border border-steel bg-midnight px-3 py-1.5 text-ivory">
          {(engines.data ?? []).map(e => <option key={e.engine_id} value={e.engine_id}>{e.engine_id}</option>)}</select></label></div>
      {engines.error && <Empty>Could not reach the API: {engines.error}. Check VITE_API_BASE_URL or set VITE_USE_MOCK=true.</Empty>}
      <div className="grid gap-8 lg:grid-cols-3"><div className="lg:col-span-2"><EngineSchematic/></div>
        <dl className="space-y-4 rounded bg-ivory p-6 text-midnight">
          {([["Engine ID", id], ["Cycles observed", cycles ?? "…"], ["Predicted RUL", p ? `${p.predicted_rul} cycles` : "Awaiting model"], ["Health class", p?.health ?? "Awaiting model"], ["Prediction time", p?.timestamp ?? "Awaiting model"]] as [string, string | number][]).map(([k, v]) =>
            <div key={k} className="flex justify-between gap-4 border-b border-silver pb-2"><dt className="text-steel">{k}</dt><dd className="font-mono text-right">{v}</dd></div>)}</dl></div></Section>

    <Section id="analytics" title="Sensor analytics" intro="Channel names and units follow the C-MAPSS documentation. Zoom with the brush below the chart.">
      {sensors.demo && <div className="mb-4 flex items-center gap-3"><DemoBadge/><span className="text-sm text-silver">Synthetic curves, not NASA data.</span></div>}
      {sensors.loading ? <Scanning/> : sensors.data ? <SensorChart series={sensors.data}/> : <Empty>{sensors.error}</Empty>}</Section>

    <Section id="rul" light title="Remaining useful life" intro="Remaining Useful Life estimates the number of operating cycles before the simulated engine reaches its failure endpoint.">
      {p ? <div className="flex flex-wrap items-center gap-10 rounded bg-midnight p-8 text-ivory"><RulGauge rul={p.predicted_rul}/>
        <p className="font-mono text-sm">Model: {p.model}{p.lower != null && ` · interval ${p.lower}–${p.upper}`}</p></div>
        : pred.loading ? <Scanning/> : <Empty>No prediction yet. The gauge appears once the prediction endpoint returns real model output. Demo mode never fabricates one.</Empty>}</Section>

    <Section id="models" title="Model intelligence" intro="Metrics appear only when the backend supplies measured values.">
      <div className="overflow-x-auto"><table className="w-full min-w-[480px] text-left text-sm"><thead className="text-silver"><tr><th className="py-2">Model</th><th>MAE</th><th>RMSE</th><th>NASA score</th></tr></thead>
        <tbody>{(metrics.data ?? []).map(m => <tr key={m.model} className="border-t border-steel"><td className="py-3">{m.model}</td>{[m.mae, m.rmse, m.nasa_score].map((v, i) => <td key={i} className="font-mono">{v ?? "Not evaluated"}</td>)}</tr>)}</tbody></table></div></Section>

    <Section id="about" title="About" intro="EngineGuard AI is a machine learning engineering portfolio project built on the NASA C-MAPSS dataset. Maintenance outputs are experimental decision support, not certified aviation guidance.">
      <Empty>SHAP explanations, Isolation Forest anomalies and maintenance priorities will render here once /api/engines/&#123;id&#125;/explanation and /api/anomalies return data.</Empty></Section>
  </main>);
}
