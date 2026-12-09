import { useState } from "react";
import Layout from "../components/layout/Layout";
import { Metric, Notice, PageTitle } from "../components/WorkUI";
import { useAuth } from "../context/AuthContext";
import { FUEL_DEFAULTS, fromProfile } from "../lib/operating";
import { money } from "../lib/display";
import { apiErrorMessage } from "../api/client";
import { planShift } from "../api/work";

const platforms = ["Uber", "Rapido", "Swiggy", "Zomato", "Blinkit", "Porter", "Other"];
const clocks = Array.from({ length: 33 }, (_, i) =>
  `${String(6 + Math.floor(i / 2)).padStart(2, "0")}:${i % 2 ? "30" : "00"}`);

function clockMinutes(clock) {
  const [hours, minutes] = clock.split(":").map(Number);
  return hours * 60 + minutes;
}

function Schedule({ title, data, start, end }) {
  const origin = clockMinutes(start);
  const length = clockMinutes(end) - origin;

  function position(interval) {
    return {
      insetInlineStart: `${100 * (clockMinutes(interval.start) - origin) / length}%`,
      width: `${100 * (clockMinutes(interval.end) - clockMinutes(interval.start)) / length}%`,
    };
  }
  return <section className="panel">
    <h2>{title}</h2>
    <p>{data.work_minutes} minutes · Estimated net {money(data.net)}</p>
    {data.slots.length > 0 && <div className="schedule-timeline" aria-hidden="true">
      <div className="schedule-scale"><span>{start}</span><span>{end}</span></div>
      <div className="schedule-track">
        {data.slots.map((slot) => <span className="schedule-work" key={slot.start} style={position(slot)} />)}
        {data.breaks.map((gap) => <span className="schedule-break" key={gap.start} style={position(gap)} />)}
      </div>
      <div className="schedule-key"><span>Work</span><span>Break</span></div>
    </div>}
    {data.slots.length ? <div className="table-scroll"><table>
      <thead><tr><th>Working slot</th><th>Estimated net</th></tr></thead>
      <tbody>{data.slots.map((slot) => <tr key={slot.start}>
        <th>{slot.start}–{slot.end}</th><td>{money(slot.net)}</td></tr>)}</tbody>
    </table></div> : <p>No working slots selected.</p>}
    {data.breaks.length > 0 && <p>Breaks: {data.breaks.map((gap) => `${gap.start}–${gap.end}`).join(", ")}</p>}
  </section>;
}

export default function ShiftPlanner() {
  const { user } = useAuth();
  const [form, setForm] = useState(() => {
    const { fuel_type, energy_price, efficiency, maintenance_per_km } = fromProfile(user);
    return { start: "09:00", end: "20:00", platform: "Swiggy", max_work_minutes: 180,
      break_minutes: 30, distance_per_slot: 8, fuel_type, energy_price, efficiency, maintenance_per_km };
  });
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  function change(values) {
    setForm((current) => ({ ...current, ...values }));
    setResult(null);
    setError("");
  }

  const field = (name) => ({ value: form[name], onChange: (event) => change({ [name]: event.target.value }) });
  const unit = FUEL_DEFAULTS[form.fuel_type].unit;

  async function submit(event) {
    event.preventDefault();
    if (form.start >= form.end) {
      setError("Choose an end time after your start time.");
      return;
    }
    setBusy(true);
    setError("");
    try {
      const { data } = await planShift({ ...form, max_work_minutes: Number(form.max_work_minutes),
        break_minutes: Number(form.break_minutes) });
      setResult(data);
    } catch (failure) {
      setResult(null);
      setError(apiErrorMessage(failure));
    } finally {
      setBusy(false);
    }
  }

  return <Layout>
    <PageTitle title="Shift planner" description="Compare an optimized schedule with an early-start schedule of the same duration." />
    <form className="panel" onSubmit={submit}>
      <fieldset disabled={busy}>
        <legend>Availability and operating assumptions</legend>
        <div className="form-grid">
          <label>Available from<select {...field("start")}>{clocks.slice(0, -1).map((time) => <option key={time}>{time}</option>)}</select></label>
          <label>Available until<select {...field("end")}>{clocks.slice(1).map((time) => <option key={time}>{time}</option>)}</select></label>
          <label>Preferred platform<select {...field("platform")}>{platforms.map((platform) => <option key={platform}>{platform}</option>)}</select></label>
          <label>Maximum work (minutes)<select {...field("max_work_minutes")}>{[30, 60, 90, 120, 150, 180, 210, 240].map((mins) => <option key={mins}>{mins}</option>)}</select></label>
          <label>Minimum break between work blocks (minutes)<select {...field("break_minutes")}>{[30, 60, 90, 120].map((mins) => <option key={mins}>{mins}</option>)}</select></label>
          <label>Distance per slot (km)<input type="number" min="1.5" max="20" step="any" required {...field("distance_per_slot")} /></label>
          <label>Energy source<select value={form.fuel_type} onChange={(event) => {
            const fuel_type = event.target.value;
            const { energy_price, efficiency } = FUEL_DEFAULTS[fuel_type];
            change({ fuel_type, energy_price, efficiency });
          }}>{Object.keys(FUEL_DEFAULTS).map((fuel) => <option key={fuel}>{fuel}</option>)}</select></label>
          <label>Energy price (₹/{unit})<input type="number" min="0" max="1000" step="any" required {...field("energy_price")} /></label>
          <label>Efficiency (km/{unit})<input type="number" min=".01" max="500" step="any" required {...field("efficiency")} /></label>
          <label>Maintenance (₹/km)<input type="number" min="0" max="100" step="any" required {...field("maintenance_per_km")} /></label>
        </div>
        <button className="action" type="submit">{busy ? "Calculating…" : "Find best schedule"}</button>
      </fieldset>
    </form>
    <Notice error>{error}</Notice>
    {result && <>
      <div className="metric-grid">
        <Metric label="Estimated net" value={money(result.recommended.net)} detail={result.method} />
        <Metric label="Working duration" value={`${result.recommended.work_minutes} min`} />
        <Metric label="Estimated gain over baseline" value={money(result.improvement)} />
      </div>
      {!result.recommended.slots.length && <Notice>No feasible schedule in this window has a positive estimated net return.</Notice>}
      <div className="two-grid">
        <Schedule title="Optimized schedule" data={result.recommended} start={form.start} end={form.end} />
        <Schedule title="Earliest feasible baseline" data={result.baseline} start={form.start} end={form.end} />
      </div>
      <p>Estimated energy and maintenance cost per slot: {money(result.cost_per_slot)}.</p>
    </>}
    <section className="panel">
      <h2>How the planner works</h2>
      <p>Dynamic programming compares working each 30-minute slot with skipping it or taking a break.
        It scores each slot using the selected platform, time period and vehicle costs. It allows at most two hours
        of consecutive work and four hours total. It can leave time unused when working would lower estimated net earnings.</p>
      <p>Predictions come from fictional data and assume one modeled trip per working slot.
        Consider road conditions, fatigue and local requirements separately.</p>
    </section>
  </Layout>;
}
