import { useState } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { api } from "../services/api";
import { useApi } from "../hooks/useApi";
import { Counter, DemoBadge, Empty, Scanning, Section } from "../components/ui";
import { RulGauge } from "../components/RulGauge";
import Hero3D from "../components/hero3d/Hero3D";
import { HeroPanels, HeroTelemetry } from "../components/HeroPanels";
import { HeroStats } from "../components/HeroStats";
import { Explainability } from "./sections/Explainability";
import { Anomalies } from "./sections/Anomalies";
import { Monitoring } from "./sections/Monitoring";
import { Maintenance } from "./sections/Maintenance";
import { ActualVsPredicted, ModelComparison } from "./sections/Evaluation";
import { SensorChart } from "../components/SensorChart";

export default function Home() {
  const [id, setId] = useState(1), reduce = useReducedMotion();
  const engines = useApi(api.engines, []), sensors = useApi(() => api.sensors(id), [id]);
  const pred = useApi(() => api.prediction(id), [id]);
  const cycles = engines.data?.find(e => e.engine_id === id)?.cycles;
  const p = pred.data;
  return (<main>
    <section id="overview" className="relative flex min-h-screen flex-col overflow-hidden pt-16">
      <div className="blueprint absolute inset-0 opacity-50" aria-hidden/>
      <div className="pointer-events-none relative z-10 mx-auto flex w-full max-w-7xl flex-1 flex-col justify-center px-5 py-14 md:px-8 lg:py-14">
        <motion.div initial={reduce ? false : { opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: .8 }} className="pointer-events-auto max-w-xl">
          <h1 className="[text-shadow:0_0_14px_#101B29,0_0_4px_#101B29] font-display text-5xl leading-[1.04] tracking-tight md:text-7xl">Predict failure.<br/>Preserve <span className="text-cyan">performance.</span></h1>
          <p className="[text-shadow:0_0_14px_#101B29,0_0_4px_#101B29] mt-6 max-w-md text-lg leading-relaxed text-silver">Intelligent engine health monitoring and remaining useful life prediction powered by machine learning.</p>
          <div className="mt-9 flex flex-wrap gap-3">
            <a href="#monitoring" className="rounded bg-cyan px-6 py-3 font-medium text-midnight hover:bg-cyan/90">Explore engine intelligence</a>
            <a href="#analytics" className="rounded border border-silver/70 px-6 py-3 hover:border-cyan hover:text-cyan">View monitoring system</a></div>
          <HeroTelemetry/></motion.div></div>
      <Hero3D/>
      <HeroPanels/>
      <HeroStats/>
    </section>

    <Monitoring engines={engines} sensors={sensors} pred={pred} id={id} setId={setId}/>

    <Section id="analytics" title="Sensor analytics" intro="Channel names and units follow the C-MAPSS documentation. Zoom with the brush below the chart.">
      {sensors.demo && <div className="mb-4 flex items-center gap-3"><DemoBadge/><span className="text-sm text-silver">Synthetic curves, not NASA data.</span></div>}
      {sensors.loading ? <Scanning/> : sensors.data ? <SensorChart series={sensors.data}/> : <Empty>{sensors.error}</Empty>}</Section>

    <Section id="rul" light title="Remaining useful life" intro="Remaining Useful Life estimates the number of operating cycles before the simulated engine reaches its failure endpoint.">
      {p ? <div className="flex flex-wrap items-center gap-10 rounded bg-midnight p-8 text-ivory"><RulGauge rul={p.predicted_rul}/>
        <p className="font-mono text-sm">Model: {p.model}{p.lower != null && ` · interval ${p.lower}–${p.upper}`}</p></div>
        : pred.loading ? <Scanning/> : <Empty>No prediction yet. The gauge appears once the prediction endpoint returns real model output. Demo mode never fabricates one.</Empty>}</Section>

    <ModelComparison/>
    <ActualVsPredicted id={id}/>
    <Explainability engines={engines.data ?? []} id={id}/>
    <Anomalies id={id} series={sensors.data}/>
    <Maintenance engines={engines.data ?? []} onSelect={setId}/>

    <Section id="about" title="About" intro="EngineGuard AI is a machine learning engineering portfolio project built on the NASA C-MAPSS dataset. Maintenance outputs are experimental decision support, not certified aviation guidance.">
      <p className="max-w-2xl text-sm text-silver">Data source: NASA C-MAPSS turbofan degradation simulation. Backend contract and endpoint list are in the README. <a className="text-cyan underline" href="#monitoring">Back to monitoring</a></p></Section>
  </main>);
}
