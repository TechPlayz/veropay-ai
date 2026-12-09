import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import Layout from "../components/layout/Layout";
import RideDecision from "../components/RideDecision";
import { ActionLink, Metric, Notice, PageTitle } from "../components/WorkUI";
import { localDate, money, percent } from "../lib/display";
import { getRideAnalysis } from "../api/analysis";
import { saveCompletedJob } from "../api/work";
import { apiErrorMessage } from "../api/client";

export default function RideAnalysis() {
  const { id } = useParams();
  const [result, setResult] = useState(null);
  const [date, setDate] = useState(localDate);
  const [payout, setPayout] = useState("");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState(null);

  useEffect(() => {
    if (!id) return;
    const controller = new AbortController();
    getRideAnalysis(id, controller.signal).then(({ data }) => {
      if (!controller.signal.aborted) setResult({ id, ride: data });
    }).catch((err) => {
      if (!controller.signal.aborted) setResult({ id, error: apiErrorMessage(err) });
    });
    return () => controller.abort();
  }, [id]);

  const ride = result?.id === id ? result?.ride : null;
  if (!ride) return <Layout><PageTitle title="Ride analysis" />
    <Notice error={Boolean(result?.error)}>{id ? result?.error || "Loading analysis…" : "Select or analyze a ride to see its results."}</Notice>
    <ActionLink to="/add-ride">Analyze a ride</ActionLink>
  </Layout>;

  const v2 = ride.v2;

  async function complete(event) {
    event.preventDefault();
    setBusy(true);
    setNotice(null);
    try {
      const { data } = await saveCompletedJob(id, { ride_date: date, actual_payout: payout === "" ? null : Number(payout) });
      setResult({ id, ride: { ...ride, job_id: data.id } });
    } catch (error) {
      setNotice({ text: apiErrorMessage(error), error: true });
    } finally {
      setBusy(false);
    }
  }

  async function copyDraft() {
    try {
      await navigator.clipboard.writeText(
        `Hello ${ride.platform} Support,\n\nPlease review the payout calculation for my ${ride.distance_km} km, ${ride.duration_minutes} minute trip. The offer shown was ${money(ride.offered_fare)}. Could you confirm the final payout and any deductions?\n\nThank you.`,
      );
      setNotice({ text: "Draft copied. Review it before sharing." });
    } catch {
      setNotice({ text: "Clipboard access is unavailable.", error: true });
    }
  }

  return <Layout>
    <PageTitle title={`${ride.platform} ride analysis`}
      description={`${ride.distance_km} km · ${ride.duration_minutes} min · ${ride.job_id ? "Completed job saved" : "Analyzed offer"}`}
      action={<ActionLink secondary to="/add-ride">Analyze another ride</ActionLink>} />
    <div className="metric-grid">
      <Metric label="Offered fare" value={money(ride.offered_fare)} />
      <Metric label="Estimated operating cost" value={money(v2?.operating_cost)} />
      <Metric label="Estimated net earnings" value={money(v2?.net_earnings)} />
      <Metric label="Estimated net per hour" value={money(v2?.net_hourly)} />
    </div>
    <section className="panel">
      <h2>Fairness comparison</h2>
      <div className="table-scroll"><table><thead><tr><th>Measure</th><th>Version 1</th><th>Version 2</th></tr></thead>
        <tbody>
          <tr><th>Estimated fair compensation</th><td>{money(ride.expected_fare)}</td><td>{money(v2?.fair_compensation)}</td></tr>
          <tr><th>Estimated compensation gap</th><td>{money(Math.max(0, ride.expected_fare - ride.offered_fare))}</td><td>{money(v2?.compensation_gap)}</td></tr>
          <tr><th>Fairness score (capped)</th><td>{percent(ride.fairness_score)}</td><td>{percent(v2?.fairness_score)}</td></tr>
          <tr><th>Fare / benchmark (uncapped)</th><td>{ride.expected_fare > 0 ? percent(ride.offered_fare / ride.expected_fare * 100) : "—"}</td><td>{percent(v2?.fairness_ratio)}</td></tr>
        </tbody></table></div>
      <p><strong>Version 1 recommendation:</strong> {ride.recommendation}. {ride.ai_explanation}</p>
      <p>These estimates use your trip details and cost assumptions. They do not establish a payment obligation.</p>
    </section>
    {v2 && <section className="panel">
      <h2>Version 2 breakdown</h2>
      <dl className="breakdown">
        <div><dt>Total travel and waiting</dt><dd>{v2.total_km} km · {v2.total_minutes} min</dd></div>
        <div><dt>Energy · {v2.inputs.fuel_type}</dt><dd>{v2.total_km} km ÷ {v2.inputs.efficiency} × {money(v2.inputs.energy_price)} = {money(v2.energy_cost)}</dd></div>
        <div><dt>Maintenance</dt><dd>{money(v2.maintenance_cost)}</dd></div>
        <div><dt>Tolls</dt><dd>{money(v2.tolls)}</dd></div>
        <div><dt>Estimated platform deduction</dt><dd>{money(v2.platform_deduction)}</dd></div>
        <div><dt>Expected payout after deductions</dt><dd>{money(v2.expected_payout)}</dd></div>
        <div><dt>Time valued at your hourly target</dt><dd>{money(v2.time_value)}</dd></div>
      </dl>
    </section>}
    <RideDecision key={ride.id} rideId={ride.id} />
    <Notice error={notice?.error}>{notice?.text}</Notice>
    <section className="panel">
      <h2>{ride.job_id ? "Completed job" : "Save a completed job"}</h2>
      {ride.job_id ? <div className="action-row"><Link className="action" to="/history">View ride history</Link>
        <button type="button" className="action secondary" onClick={copyDraft}>Copy payment review draft</button></div>
        : <form onSubmit={complete}>
          <p>Save only if you completed this ride. You can record the amount received later in History.</p>
          <div className="form-grid">
            <label>Completion date<input type="date" required max={localDate()} value={date} onChange={(event) => setDate(event.target.value)} /></label>
            <label>Received payout (₹, optional)<input type="number" min="0" max="100000" step=".01" value={payout}
              onChange={(event) => setPayout(event.target.value)} /></label>
          </div>
          <button className="action" type="submit" disabled={busy}>{busy ? "Saving…" : "Save completed job"}</button>
        </form>}
    </section>
  </Layout>;
}
