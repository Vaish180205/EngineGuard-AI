export type Level = "low" | "medium" | "high";
// Relative ranking within the returned anomaly scores (higher score = more anomalous is ASSUMED; see README).
export function severity(score: number, all: number[]): Level {
  const s = [...all].sort((a, b) => a - b), q = (p: number) => s[Math.floor(p * (s.length - 1))];
  return s.length > 1 && score >= q(2 / 3) ? "high" : s.length > 1 && score >= q(1 / 3) ? "medium" : s.length > 1 ? "low" : "medium";
}
