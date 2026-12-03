import { animate, useInView, useReducedMotion } from "framer-motion";
import { useEffect, useRef, useState, ReactNode } from "react";
export const DemoBadge = () => <span className="rounded-sm border border-amber/60 bg-amber/10 px-2 py-0.5 font-mono text-xs text-amber">DEMO DATA</span>;
export const Scanning = ({ label = "Acquiring telemetry" }: { label?: string }) => (
  <div role="status" className="relative h-1 w-full max-w-xs overflow-hidden rounded bg-steel/50"><div className="scanline absolute h-full w-1/3 bg-cyan"/><span className="sr-only">{label}</span></div>);
export function Counter({ to }: { to: number }) {
  const ref = useRef<HTMLSpanElement>(null), inView = useInView(ref, { once: true }), reduce = useReducedMotion(), [v, setV] = useState(0);
  useEffect(() => { if (!inView) return; if (reduce) { setV(to); return; } const c = animate(0, to, { duration: 1.6, onUpdate: x => setV(Math.round(x)) }); return () => c.stop(); }, [inView, to, reduce]);
  return <span ref={ref}>{v}</span>;
}
export const Section = ({ id, title, intro, children, light }: { id: string; title: string; intro?: string; children: ReactNode; light?: boolean }) => (
  <section id={id} className={light ? "bg-ivory text-midnight" : "border-t border-steel/60 bg-charcoal"}>
    <div className="mx-auto max-w-7xl px-5 py-20 md:px-8">
      <h2 className="font-display text-3xl md:text-4xl">{title}</h2>
      {intro && <p className={`mt-3 max-w-2xl ${light ? "text-steel" : "text-silver"}`}>{intro}</p>}
      <div className="mt-10">{children}</div></div></section>);
export const Empty = ({ children }: { children: ReactNode }) => <p className="rounded border border-dashed border-steel p-6 text-sm text-silver">{children}</p>;
export const Panel = ({ title, note, children }: { title: string; note?: string; children: ReactNode }) => (
  <div><h3 className="font-display text-xl">{title}</h3>{note && <p className="mb-4 mt-1 text-xs text-silver">{note}</p>}<div className={note ? "" : "mt-4"}>{children}</div></div>);
export function AsyncPanel({ loading, error, onRetry, empty, demo, emptyText, children }: { loading?: boolean; error?: string; onRetry?: () => void; empty?: boolean; demo?: boolean; emptyText: string; children: ReactNode }) {
  if (loading) return <div className="space-y-3 py-6"><Scanning label="Loading"/><p className="text-sm text-silver">Loading…</p></div>;
  if (error) return (<div role="alert" className="rounded border border-coral/60 bg-coral/10 p-5 text-sm"><p className="font-medium text-coral">Request failed</p><p className="mt-1 text-silver">{error}</p>
    {onRetry && <button onClick={onRetry} className="mt-3 rounded border border-coral px-3 py-1.5 text-coral hover:bg-coral/10">Retry</button>}</div>);
  if (empty) return <Empty>{demo ? "Awaiting model. Demo mode never fabricates ML results. Set VITE_USE_MOCK=false and connect the backend to populate this panel." : emptyText}</Empty>;
  return <>{children}</>;
}
const LV = { high: ["High", "border-coral text-coral"], medium: ["Medium", "border-amber text-amber"], low: ["Low", "border-cyan text-cyan"] } as const;
export const SeverityBadge = ({ level, label }: { level: "low" | "medium" | "high"; label?: string }) =>
  <span className={`rounded-sm border px-2 py-0.5 font-mono text-xs ${LV[level][1]}`}>{label ?? LV[level][0]}</span>;
