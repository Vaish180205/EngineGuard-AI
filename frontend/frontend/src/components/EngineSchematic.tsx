import { motion } from "framer-motion";
import { useState } from "react";
// Conceptual component markers only: NOT a documented sensor-to-location mapping for C-MAPSS.
const PARTS = [
 { k: "Fan", x: 70, y: 100, d: "Draws air in; most of it bypasses the core. The Nf (physical fan speed) channel relates to this module's operation." },
 { k: "Compressor", x: 170, y: 100, d: "Raises air pressure. Outlet temperature and pressure channels (T24, T30, P30, Ps30) describe compressor-stage conditions." },
 { k: "Combustor", x: 260, y: 100, d: "Burns fuel with compressed air. The dataset provides a fuel-flow ratio channel (phi), not a combustor-location probe." },
 { k: "Turbine", x: 340, y: 100, d: "Extracts energy to drive fan and compressor. T50 (LPT outlet temperature) and W32 (LPT coolant bleed) relate to it." },
 { k: "Exhaust", x: 420, y: 100, d: "Expels the hot core flow and bypass air." },
];
export function EngineSchematic({ compact }: { compact?: boolean }) {
  const [sel, setSel] = useState(PARTS[1]);
  return (<div>
    <svg viewBox="0 0 480 205" className="w-full" role="group" aria-label="Conceptual turbofan schematic">
      <path d="M30 55 L30 145 L50 150 L440 130 L470 112 L470 88 L440 70 L50 50Z" fill="#182735" stroke="#B9C5CD" strokeWidth="1.5"/>
      <path d="M50 62 L440 78 L440 122 L50 138Z" fill="#101B29" stroke="#344B5D"/>
      <ellipse cx="42" cy="100" rx="12" ry="46" fill="#344B5D" stroke="#B9C5CD"/>
      {[0,1,2,3,4,5].map(i => <motion.line key={i} x1="42" y1="100" x2="42" y2={58 + i * 17} stroke="#F2F0E9" strokeWidth="2" animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 6, ease: "linear" }} style={{ originX: "42px", originY: "100px" }}/>)}
      <line x1="30" y1="170" x2="470" y2="170" stroke="#55D6E8" strokeDasharray="3 4"/><text x="250" y="190" textAnchor="middle" className="fill-cyan font-mono" fontSize="9">conceptual schematic, not to scale</text>
      {PARTS.map(p => (<g key={p.k} tabIndex={0} role="button" aria-label={p.k} className="cursor-pointer" onClick={() => setSel(p)} onKeyDown={e => e.key === "Enter" && setSel(p)}>
        <circle cx={p.x} cy={p.y} r="7" className="pulse" fill="none" stroke="#55D6E8"/><circle cx={p.x} cy={p.y} r="6" fill={sel.k === p.k ? "#E9A94B" : "#55D6E8"}/></g>))}
    </svg>
    {!compact && <div className="mt-3 rounded border border-steel bg-midnight p-4"><p className="font-display text-xl">{sel.k}</p><p className="mt-1 text-sm text-silver">{sel.d}</p></div>}
  </div>);
}
