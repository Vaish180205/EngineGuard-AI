// Conceptual engine modules. Dataset channels listed are related by name/definition only; C-MAPSS documents no physical sensor positions.
export type PartId = "fan" | "compressor" | "combustor" | "turbine" | "exhaust";
export interface PartDef { id: PartId; name: string; tag: string; cx: number; len: number; r: number; my: number; desc: string; channels: string[] }
export const PARTS: PartDef[] = [
  { id: "fan", name: "Fan", tag: "Nf", cx: 2.75, len: 0.9, r: 1.4, my: 1.5, desc: "Draws air in; most of it bypasses the core. The Nf (physical fan speed) channel relates to this module's operation.", channels: ["s_8"] },
  { id: "compressor", name: "Compressor", tag: "T24 · T30 · P30", cx: 1.05, len: 1.9, r: 0.7, my: 0.95, desc: "Raises air pressure in stages. Outlet temperature and pressure channels (T24, T30, P30, Ps30) describe compressor conditions.", channels: ["s_2", "s_3", "s_7", "s_11"] },
  { id: "combustor", name: "Combustor", tag: "phi", cx: -0.45, len: 0.9, r: 0.65, my: 0.85, desc: "Burns fuel with compressed air. The dataset has a fuel-flow ratio channel (phi), not a combustor-location probe.", channels: ["s_12"] },
  { id: "turbine", name: "Turbine", tag: "T50 · W32", cx: -1.6, len: 1.2, r: 0.6, my: 0.8, desc: "Extracts energy to drive fan and compressor. T50 (LPT outlet temperature) and W32 (LPT coolant bleed) relate to it.", channels: ["s_4", "s_21"] },
  { id: "exhaust", name: "Exhaust", tag: "—", cx: -2.8, len: 0.9, r: 0.5, my: 0.7, desc: "Expels the hot core flow. No C-MAPSS channel is documented here.", channels: [] },
];
