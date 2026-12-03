import { motion, useReducedMotion } from "framer-motion";
import { useState } from "react";
import { EngineSchematic } from "./EngineSchematic";
// Overlay coordinates are in photo space (1280x640). Positions are illustrative, NOT documented sensor locations.
const C = { x: 400, y: 315 };
const TAGS = [
  { k: "Nf", x: 400, y: 315, lx: 250, ly: 70, anchor: "end" as const },
  { k: "T24 · T30 · P30", x: 790, y: 250, lx: 760, ly: 85, anchor: "start" as const },
  { k: "T50", x: 905, y: 430, lx: 960, ly: 560, anchor: "start" as const },
];
export function HeroVisual() {
  const [photo, setPhoto] = useState(true), reduce = useReducedMotion();
  const spin = (d: number, dir: 1 | -1) => reduce ? undefined : { rotate: 360 * dir };
  return (
    <div className="relative w-full lg:absolute lg:right-0 lg:top-1/2 lg:w-[68%] lg:-translate-y-1/2">
      <motion.figure initial={reduce ? false : { opacity: 0, scale: 1.03 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 1.4, ease: "easeOut" }} className="relative aspect-[2/1] w-full">
        {photo ? <img src="/engine-hero.jpg" alt="Commercial turbofan engine in a maintenance hangar" onError={() => setPhoto(false)}
            className="absolute inset-0 h-full w-full object-cover brightness-[.8] [-webkit-mask-image:linear-gradient(to_right,transparent_0%,#000_32%)] [mask-image:linear-gradient(to_right,transparent_0%,#000_32%)]"/>
          : <div className="absolute inset-0 flex items-center px-8"><div className="w-full"><EngineSchematic compact/></div></div>}
        <div className="pointer-events-none absolute inset-x-0 bottom-0 h-1/4 bg-gradient-to-t from-midnight to-transparent" aria-hidden/>
        <div className="pointer-events-none absolute inset-x-0 top-0 h-1/6 bg-gradient-to-b from-midnight/80 to-transparent" aria-hidden/>
        {photo && <svg viewBox="0 0 1280 640" className="absolute inset-0 h-full w-full" aria-hidden>
          <motion.g style={{ transformOrigin: `${C.x}px ${C.y}px` }} animate={spin(90, 1)} transition={{ repeat: Infinity, duration: 120, ease: "linear" }}>
            <circle cx={C.x} cy={C.y} r="292" fill="none" stroke="#55D6E8" strokeOpacity=".55" strokeDasharray="2 9"/>
            {Array.from({ length: 72 }, (_, i) => <line key={i} x1={C.x} x2={C.x} y1={C.y - 304} y2={C.y - (i % 6 ? 298 : 310)} stroke="#55D6E8" strokeOpacity=".5" transform={`rotate(${i * 5} ${C.x} ${C.y})`}/>)}</motion.g>
          <motion.g style={{ transformOrigin: `${C.x}px ${C.y}px` }} animate={spin(160, -1)} transition={{ repeat: Infinity, duration: 180, ease: "linear" }}>
            <circle cx={C.x} cy={C.y} r="335" fill="none" stroke="#E9A94B" strokeWidth="2" strokeOpacity=".75" strokeDasharray="190 1914"/></motion.g>
          <circle cx={C.x} cy={C.y} r="255" fill="none" stroke="#55D6E8" strokeOpacity=".25"/>
          <g stroke="#55D6E8" strokeOpacity=".7" fill="none"><line x1={C.x - 215} x2={C.x + 215} y1="610" y2="610"/><line x1={C.x - 215} x2={C.x - 215} y1="600" y2="620"/><line x1={C.x + 215} x2={C.x + 215} y1="600" y2="620"/></g>
          <text x={C.x} y="598" textAnchor="middle" fill="#55D6E8" fontSize="15" fontFamily="IBM Plex Mono, monospace">fan inlet</text>
          {TAGS.map((t, i) => (<g key={t.k}>
            <polyline points={`${t.x},${t.y} ${t.lx},${t.ly} ${t.lx + (t.anchor === "end" ? -70 : 70)},${t.ly}`} fill="none" stroke="#55D6E8" strokeOpacity=".6"/>
            <motion.circle cx={t.x} cy={t.y} r="6" fill="none" stroke="#55D6E8" style={{ transformOrigin: `${t.x}px ${t.y}px` }} animate={reduce ? undefined : { scale: [1, 3.2], opacity: [.8, 0] }} transition={{ repeat: Infinity, duration: 2.6, delay: i * .5, ease: "easeOut" }}/>
            <circle cx={t.x} cy={t.y} r="5" fill="#55D6E8"/>
            <text x={t.lx + (t.anchor === "end" ? -78 : 78)} y={t.ly + 5} textAnchor={t.anchor} fill="#F2F0E9" fontSize="17" fontFamily="IBM Plex Mono, monospace">{t.k}</text></g>))}</svg>}
        {photo && <motion.div aria-hidden className="pointer-events-none absolute inset-y-0 w-px bg-cyan/60" initial={{ left: "30%" }} animate={reduce ? undefined : { left: ["12%", "92%"] }} transition={{ repeat: Infinity, repeatType: "reverse", duration: 9, ease: "easeInOut" }}/>}
      </motion.figure>
      <p className="mt-2 px-1 font-mono text-[11px] text-silver lg:absolute lg:bottom-0 lg:right-4 lg:mt-0 lg:translate-y-6">{photo ? "Overlay positions are illustrative, not documented C-MAPSS sensor locations." : "Conceptual schematic. Add a photo at public/engine-hero.jpg."}</p>
    </div>);
}
