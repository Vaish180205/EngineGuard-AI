// DEMO DATA ONLY. Synthetic curves for UI development. Nothing here is a model output.
import type { EngineSummary, SensorSeries } from "../types";
import { SENSORS } from "../utils/cmapss";
export const mockEngines = (): EngineSummary[] => [1,2,3,4,5].map(i => ({ engine_id: i, cycles: 150 + i * 23 }));
const rnd = (seed: number) => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
export function mockSensors(id: number): SensorSeries {
  const n = mockEngines().find(e => e.engine_id === id)?.cycles ?? 180, r = rnd(id * 97 + 1);
  const cycles = Array.from({ length: n }, (_, i) => i + 1), data: Record<string, number[]> = {};
  SENSORS.forEach((s, k) => { const base = 100 + k * 40, dir = k % 2 ? -1 : 1;
    data[s.key] = cycles.map(c => +(base + dir * 0.00012 * base * c * c / 4 + (r() - .5) * base * .01 + (c % 61 === 0 ? base * .03 : 0)).toFixed(2)); });
  return { engine_id: id, cycles, data, simulated: true };
}
