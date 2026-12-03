import { Cog } from "lucide-react";
import Home from "./pages/Home";
const LINKS = [["overview","Overview"],["monitoring","Engine Monitoring"],["analytics","Sensor Analytics"],["rul","RUL Prediction"],["models","Model Intelligence"],["explainability","Explainability"],["anomalies","Anomalies"],["maintenance","Maintenance"],["about","About"]];
export default function App() {
  return (<>
    <header className="fixed inset-x-0 top-0 z-50 border-b border-steel bg-midnight/90 backdrop-blur">
      <nav className="mx-auto flex h-16 max-w-7xl items-center justify-between px-5 md:px-8" aria-label="Primary">
        <a href="#overview" className="flex items-center gap-2 font-display text-lg"><Cog className="text-cyan" size={22}/>EngineGuard AI</a>
        <ul className="hidden gap-5 text-sm text-silver xl:flex">{LINKS.map(([id, l]) => <li key={id}><a className="py-2 hover:text-cyan" href={`#${id}`}>{l}</a></li>)}</ul>
        <details className="relative xl:hidden"><summary className="cursor-pointer text-sm">Menu</summary>
          <ul className="absolute right-0 mt-3 w-52 rounded border border-steel bg-charcoal p-3 text-sm">{LINKS.map(([id, l]) => <li key={id}><a className="block py-2" href={`#${id}`}>{l}</a></li>)}</ul></details></nav></header>
    <Home/></>);
}
