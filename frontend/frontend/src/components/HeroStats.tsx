import { Database, Radio, SlidersHorizontal } from "lucide-react";
import { Counter } from "./ui";
const STATS = [[Radio, 21, "Sensor channels"], [SlidersHorizontal, 3, "Operational settings"], [Database, 4, "C-MAPSS subsets"]] as const;
export const HeroStats = () => (
  <dl className="relative z-10 mx-auto grid w-full max-w-7xl divide-steel border-t border-steel bg-midnight/80 sm:grid-cols-3 sm:divide-x">
    {STATS.map(([Icon, n, label]) => (<div key={label} className="flex items-center gap-4 px-6 py-5 md:px-8">
      <span className="grid h-12 w-12 place-items-center rounded border border-steel text-cyan"><Icon size={24} strokeWidth={1.5}/></span>
      <div><dt className="order-2 text-sm text-silver">{label}</dt><dd className="font-display text-4xl leading-none md:text-5xl"><Counter to={n}/></dd></div></div>))}</dl>);
