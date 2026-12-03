import { Component, lazy, ReactNode, Suspense, useMemo, useState } from "react";
import { useReducedMotion } from "framer-motion";
import { Pause, Play, RotateCcw, X } from "lucide-react";
import { HeroVisual } from "../HeroVisual";
import { Scanning } from "../ui";
import { PARTS, PartId } from "./parts";
const EngineScene = lazy(() => import("./EngineScene"));
export const webglOk = () => { try { const c = document.createElement("canvas"); return !!(c.getContext("webgl2") || c.getContext("webgl")); } catch { return false; } };
export class Boundary extends Component<{ fallback: ReactNode; children: ReactNode }, { err: boolean }> {
  state = { err: false }; static getDerivedStateFromError() { return { err: true }; }
  render() { return this.state.err ? this.props.fallback : this.props.children; }
}
const btn = "inline-flex items-center gap-1.5 rounded border border-cyan/40 bg-midnight/70 px-3 py-1.5 text-xs text-ivory backdrop-blur-sm hover:border-cyan hover:text-cyan";
export default function Hero3D() {
  const reduce = !!useReducedMotion(), ok = useMemo(webglOk, []);
  const [sel, setSel] = useState<PartId | null>(null), [auto, setAuto] = useState(true), [reset, setReset] = useState(0);
  const p = PARTS.find(x => x.id === sel);
  if (!ok) return <HeroVisual/>;
  return (<Boundary fallback={<HeroVisual/>}>
    <div className="relative h-[460px] w-full sm:h-[540px] lg:absolute lg:bottom-28 lg:right-0 lg:top-16 lg:h-auto lg:w-[66%] xl:right-[17rem] xl:w-[54%]">
      <div className="absolute inset-0 [-webkit-mask-image:linear-gradient(to_right,transparent,#000_16%)] [mask-image:linear-gradient(to_right,transparent,#000_16%)]"><Suspense fallback={<div className="grid h-full place-items-center"><Scanning label="Loading 3D engine"/></div>}>
        <EngineScene selected={sel} onSelect={setSel} reduce={reduce} autoRotate={auto && !reduce && !sel} resetKey={reset}/></Suspense></div>
      <span className="pointer-events-none absolute left-3 top-3 rounded-sm border border-cyan/30 px-2 py-0.5 font-mono text-[10px] text-silver">PROCEDURAL 3D MODEL · CONCEPTUAL</span>
      {p ? <div role="status" className="absolute bottom-16 right-3 w-72 max-w-[90%] rounded sm:right-16 border border-cyan/30 bg-midnight/80 p-4 backdrop-blur-sm">
          <div className="flex items-start justify-between gap-3"><h3 className="font-display text-xl">{p.name}</h3><button aria-label="Clear selection" onClick={() => setSel(null)} className="text-silver hover:text-cyan"><X size={16}/></button></div>
          <p className="mt-1 text-sm text-silver">{p.desc}</p><p className="mt-2 font-mono text-[11px] text-amber">Conceptual module. Not a documented sensor location.</p></div>
        : <p className="pointer-events-none absolute bottom-14 left-1/2 -translate-x-1/2 whitespace-nowrap font-mono text-[11px] text-silver">Drag to rotate · scroll to zoom · click a component</p>}
      <div className="absolute bottom-3 left-1/2 flex -translate-x-1/2 gap-2">
        <button className={btn} onClick={() => { setSel(null); setReset(r => r + 1); }}><RotateCcw size={13}/>Reset view</button>
        <button className={btn} aria-pressed={auto} onClick={() => setAuto(a => !a)}>{auto ? <Pause size={13}/> : <Play size={13}/>}Auto-rotate</button></div></div>
  </Boundary>);
}
