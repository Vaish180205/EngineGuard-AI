import { useState } from "react";
import type { FormEvent } from "react";
import { LoaderCircle, Plus, Trash2 } from "lucide-react";
import { api } from "../services/api";
import type { Health, Prediction } from "../types";
import { Panel, Section } from "../components/ui";

const SENSOR_IDS = Array.from({ length: 21 }, (_, index) => index + 1);
const SETTING_IDS = [1, 2, 3];
const HEALTH_STYLES: Record<Health, string> = {
  healthy: "border-cyan/60 bg-cyan/10 text-cyan",
  watch: "border-amber/60 bg-amber/10 text-amber",
  critical: "border-coral/60 bg-coral/10 text-coral",
};

type Reading = Record<string, string>;

function createReading(): Reading {
  const reading: Reading = { cycle: "" };
  for (const id of SETTING_IDS) reading[`op_setting_${id}`] = "";
  for (const id of SENSOR_IDS) reading[`sensor_${id}`] = "";
  return reading;
}

function NumberField({
  id,
  label,
  value,
  onChange,
  min,
  step = "any",
}: {
  id: string;
  label: string;
  value: string;
  onChange: (value: string) => void;
  min?: number;
  step?: string;
}) {
  return (
    <label htmlFor={id} className="block text-xs text-silver">
      {label}
      <input
        id={id}
        name={id}
        type="number"
        min={min}
        step={step}
        required
        value={value}
        onChange={event => onChange(event.target.value)}
        className="mt-1.5 w-full rounded border border-steel bg-charcoal px-3 py-2 font-mono text-sm text-ivory placeholder:text-silver/50 focus:border-cyan"
      />
    </label>
  );
}

function finiteNumber(value: string, label: string): number {
  if (!value.trim()) throw new Error(`${label} is required.`);
  const parsed = Number(value);
  if (!Number.isFinite(parsed)) throw new Error(`${label} must be a finite number.`);
  return parsed;
}

export default function CustomPrediction() {
  const [engineId, setEngineId] = useState("");
  const [readings, setReadings] = useState<Reading[]>([
    createReading(),
    createReading(),
    createReading(),
  ]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [prediction, setPrediction] = useState<Prediction | null>(null);

  const updateReading = (index: number, field: string, value: string) => {
    setReadings(current => current.map((reading, row) =>
      row === index ? { ...reading, [field]: value } : reading,
    ));
    setError(null);
    setPrediction(null);
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError(null);
    setPrediction(null);

    let engineNumber: number;
    let completeReadings: Array<Record<string, number>>;
    try {
      engineNumber = finiteNumber(engineId, "Engine ID");
      if (!Number.isInteger(engineNumber) || engineNumber < 1) {
        throw new Error("Engine ID must be a positive integer.");
      }
      if (readings.length < 3) {
        throw new Error("Enter at least three complete cycle readings.");
      }

      completeReadings = readings.map((reading, index) => {
        const row: Record<string, number> = {};
        row.cycle = finiteNumber(reading.cycle, `Cycle ${index + 1}`);
        if (!Number.isInteger(row.cycle) || row.cycle < 1) {
          throw new Error(`Cycle ${index + 1} must be a positive integer.`);
        }
        for (const id of SETTING_IDS) {
          const key = `op_setting_${id}`;
          row[key] = finiteNumber(reading[key], `Cycle ${index + 1}, operating setting ${id}`);
        }
        for (const id of SENSOR_IDS) {
          const key = `sensor_${id}`;
          row[key] = finiteNumber(reading[key], `Cycle ${index + 1}, sensor ${id}`);
        }
        return row;
      });

      completeReadings.sort((a, b) => a.cycle - b.cycle);
      for (let index = 1; index < completeReadings.length; index += 1) {
        if (completeReadings[index].cycle !== completeReadings[index - 1].cycle + 1) {
          throw new Error("Cycle numbers must be unique and consecutive.");
        }
      }
    } catch (validationError) {
      setError(validationError instanceof Error ? validationError.message : "Check the entered readings.");
      return;
    }

    const sensors: Record<string, number[]> = {
      engine_id: completeReadings.map(() => engineNumber),
      cycle: completeReadings.map(reading => reading.cycle),
    };
    for (const id of SETTING_IDS) {
      const key = `op_setting_${id}`;
      sensors[key] = completeReadings.map(reading => reading[key]);
    }
    for (const id of SENSOR_IDS) {
      const key = `sensor_${id}`;
      sensors[key] = completeReadings.map(reading => reading[key]);
    }

    setLoading(true);
    try {
      setPrediction(await api.predict(sensors));
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Prediction request failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="pt-16">
      <Section
        id="custom-prediction"
        title="Custom Prediction"
        intro="Enter a complete sequence of engine readings to request an RUL prediction from the trained FD001 model."
      >
        <form onSubmit={handleSubmit} className="space-y-8">
          <div className="rounded border border-cyan/25 bg-midnight/70 p-5">
            <Panel title="Engine" note="One engine ID is shared by every cycle in this prediction.">
              <div className="max-w-sm">
                <NumberField
                  id="engine-id"
                  label="Engine ID"
                  value={engineId}
                  min={1}
                  step="1"
                  onChange={value => {
                    setEngineId(value);
                    setError(null);
                    setPrediction(null);
                  }}
                />
              </div>
            </Panel>
          </div>

          <div>
            <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
              <div>
                <h3 className="font-display text-xl">Cycle readings</h3>
                <p className="mt-1 text-sm text-silver">
                  At least three consecutive, fully populated cycles are required for rolling features.
                </p>
              </div>
              <button
                type="button"
                onClick={() => {
                  setReadings(current => [...current, createReading()]);
                  setError(null);
                  setPrediction(null);
                }}
                className="inline-flex items-center gap-2 rounded border border-cyan/50 px-3 py-2 text-sm text-cyan hover:bg-cyan/10"
              >
                <Plus size={16} aria-hidden />
                Add cycle
              </button>
            </div>

            <div className="space-y-5">
              {readings.map((reading, index) => (
                <article key={index} className="rounded border border-steel bg-midnight/70 p-4 sm:p-5">
                  <div className="mb-5 flex items-center justify-between gap-3">
                    <h4 className="font-display text-lg">Reading {index + 1}</h4>
                    <button
                      type="button"
                      disabled={readings.length <= 3}
                      onClick={() => {
                        setReadings(current => current.filter((_, row) => row !== index));
                        setError(null);
                        setPrediction(null);
                      }}
                      className="inline-flex items-center gap-1.5 rounded border border-steel px-2.5 py-1.5 text-xs text-silver hover:border-coral hover:text-coral disabled:cursor-not-allowed disabled:opacity-40"
                      aria-label={`Remove reading ${index + 1}`}
                    >
                      <Trash2 size={14} aria-hidden />
                      Remove
                    </button>
                  </div>

                  <div className="grid gap-5">
                    <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                      <NumberField
                        id={`cycle-${index}`}
                        label="Cycle"
                        value={reading.cycle}
                        min={1}
                        step="1"
                        onChange={value => updateReading(index, "cycle", value)}
                      />
                    </div>

                    <fieldset>
                      <legend className="mb-3 text-sm font-medium text-ivory">Operating settings</legend>
                      <div className="grid gap-3 sm:grid-cols-3">
                        {SETTING_IDS.map(id => {
                          const key = `op_setting_${id}`;
                          return (
                            <NumberField
                              key={key}
                              id={`${key}-${index}`}
                              label={`Setting ${id}`}
                              value={reading[key]}
                              onChange={value => updateReading(index, key, value)}
                            />
                          );
                        })}
                      </div>
                    </fieldset>

                    <fieldset>
                      <legend className="mb-3 text-sm font-medium text-ivory">Sensor readings</legend>
                      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4 2xl:grid-cols-5">
                        {SENSOR_IDS.map(id => {
                          const key = `sensor_${id}`;
                          return (
                            <NumberField
                              key={key}
                              id={`${key}-${index}`}
                              label={`Sensor ${id}`}
                              value={reading[key]}
                              onChange={value => updateReading(index, key, value)}
                            />
                          );
                        })}
                      </div>
                    </fieldset>
                  </div>
                </article>
              ))}
            </div>
          </div>

          {error && (
            <div role="alert" className="rounded border border-coral/60 bg-coral/10 p-4 text-sm text-coral">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="inline-flex items-center gap-2 rounded bg-cyan px-5 py-3 font-medium text-midnight hover:bg-cyan/90 disabled:cursor-wait disabled:opacity-60"
          >
            {loading && <LoaderCircle size={17} className="animate-spin" aria-hidden />}
            {loading ? "Predicting…" : "Predict RUL"}
          </button>

          {prediction && (
            <section aria-live="polite" className="rounded border border-cyan/30 bg-midnight p-6">
              <h3 className="font-display text-2xl">Prediction result</h3>
              <div className="mt-5 grid gap-5 sm:grid-cols-2">
                <div>
                  <p className="text-sm text-silver">Predicted remaining useful life</p>
                  <p className="mt-1 font-display text-4xl text-cyan">
                    {prediction.predicted_rul} <span className="text-lg">cycles</span>
                  </p>
                </div>
                <div>
                  <p className="text-sm text-silver">Engine health</p>
                  <span className={`mt-2 inline-flex rounded border px-3 py-1.5 font-mono text-sm capitalize ${HEALTH_STYLES[prediction.health]}`}>
                    {prediction.health}
                  </span>
                </div>
              </div>
              <p className="mt-4 text-xs text-silver">Result returned by the existing trained model. This is experimental decision support, not certified maintenance guidance.</p>
            </section>
          )}
        </form>
      </Section>
    </main>
  );
}
