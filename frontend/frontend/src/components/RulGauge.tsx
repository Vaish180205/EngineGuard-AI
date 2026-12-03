import { motion, useReducedMotion } from "framer-motion";
export function RulGauge({ rul, max = 200 }: { rul: number; max?: number }) {
  const reduce = useReducedMotion(), f = Math.min(rul / max, 1), color = f > .5 ? "#55D6E8" : f > .2 ? "#E9A94B" : "#E56B63";
  return (<svg viewBox="0 0 200 120" role="img" aria-label={`Predicted RUL ${rul} cycles`} className="w-full max-w-xs">
    <path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#344B5D" strokeWidth="12" strokeLinecap="round"/>
    <motion.path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke={color} strokeWidth="12" strokeLinecap="round" pathLength={1} strokeDasharray={1} initial={{ strokeDashoffset: reduce ? 1 - f : 1 }} animate={{ strokeDashoffset: 1 - f }} transition={{ duration: 1.2 }}/>
    <text x="100" y="90" textAnchor="middle" className="fill-ivory font-display" fontSize="34">{rul}</text>
    <text x="100" y="108" textAnchor="middle" className="fill-silver font-mono" fontSize="9">cycles (scale 0–{max})</text></svg>);
}
