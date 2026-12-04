import { useEffect, useState } from "react";
import { Cog } from "lucide-react";
import Home from "./pages/Home";
import CustomPrediction from "./pages/CustomPrediction";
const LINKS = [["overview","Overview"],["monitoring","Engine Monitoring"],["analytics","Sensor Analytics"],["rul","RUL Prediction"],["models","Model Intelligence"],["explainability","Explainability"],["anomalies","Anomalies"],["maintenance","Maintenance"],["about","About"],["custom-prediction","Custom Prediction"]];
export default function App() {
  const [customPrediction, setCustomPrediction] = useState(() => window.location.hash === "#custom-prediction");

  useEffect(() => {
    const handleHashChange = () => setCustomPrediction(window.location.hash === "#custom-prediction");
    window.addEventListener("hashchange", handleHashChange);
    return () => window.removeEventListener("hashchange", handleHashChange);
  }, []);

  useEffect(() => {
    if (customPrediction) {
      window.scrollTo({ top: 0, behavior: "auto" });
      return;
    }

    const sectionId = window.location.hash.slice(1);
    if (!sectionId) return;
    const frame = window.requestAnimationFrame(() => {
      document.getElementById(sectionId)?.scrollIntoView();
    });
    return () => window.cancelAnimationFrame(frame);
  }, [customPrediction]);

  return (<>
    <header className="fixed inset-x-0 top-0 z-50 border-b border-steel bg-midnight/90 backdrop-blur">
      <nav className="mx-auto flex h-16 max-w-7xl items-center justify-between px-5 md:px-8" aria-label="Primary">
        <a href="#overview" className="flex items-center gap-2 font-display text-lg"><Cog className="text-cyan" size={22}/>EngineGuard AI</a>
        <ul className="hidden gap-5 text-sm text-silver xl:flex">{LINKS.map(([id, l]) => <li key={id}><a className={`py-2 hover:text-cyan ${id === "custom-prediction" ? "whitespace-nowrap" : ""}`} href={`#${id}`}>{l}</a></li>)}</ul>
        <details className="relative xl:hidden"><summary className="cursor-pointer text-sm">Menu</summary>
          <ul className="absolute right-0 mt-3 w-52 rounded border border-steel bg-charcoal p-3 text-sm">{LINKS.map(([id, l]) => <li key={id}><a className="block py-2" href={`#${id}`} onClick={event => event.currentTarget.closest("details")?.removeAttribute("open")}>{l}</a></li>)}</ul></details></nav></header>
    {customPrediction ? <CustomPrediction/> : <Home/>}</>);
}
