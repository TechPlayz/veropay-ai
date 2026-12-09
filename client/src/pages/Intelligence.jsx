import { useEffect, useState } from "react";
import Layout from "../components/layout/Layout";
import { ActionLink, Metric, Notice, PageTitle } from "../components/WorkUI";
import { money, percent } from "../lib/display";
import { getAnomalies, predictEarnings } from "../api/work";
import { apiErrorMessage } from "../api/client";

function Evaluation({ metrics, anomaly = false }) {
  const measures = anomaly ? [["Precision", percent(metrics.precision * 100)], ["Recall", percent(metrics.recall * 100)],
    ["F1", metrics.f1.toFixed(3)]] : [["MAE", money(metrics.mae)], ["RMSE", money(metrics.rmse)], ["R²", metrics.r2.toFixed(3)]];
  return <><div className="metric-grid">{measures.map(([label, value]) => <Metric key={label} label={label} value={value} />)}</div>
    <p className="help">Evaluation uses {metrics.evaluation_count} fictional rides from a separate fixed-seed sample.
      Real-world accuracy is unverified.</p></>;
}

export function Anomalies() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [flagOnly, setFlagOnly] = useState(true);
  useEffect(() => {
    let active = true;
    getAnomalies().then((response) => { if (active) setData(response.data); })
      .catch((failure) => { if (active) setError(apiErrorMessage(failure)); });
    return () => { active = false; };
  }, []);
  const records = data?.records.filter((row) => !flagOnly || row.flagged).sort((a, b) => b.score - a.score);
  return <Layout>
    <PageTitle title="Payment anomalies" description="Review unusual payouts against the expected amount on your completed jobs."
      action={<ActionLink secondary to="/history">Record payouts</ActionLink>} />
    <Notice error={Boolean(error)}>{error || (!data ? "Evaluating payouts…" : "")}</Notice>
    {data && <>
      <section className="panel"><h2>{data.method}</h2>
        <p>Positive scores flag a record for review. An unusual record does not establish fraud or a payment error.</p>
        <Evaluation metrics={data.metrics} anomaly /></section>
      <section className="panel"><div className="panel-header"><h2>Payment review</h2>
        <label className="checkbox"><input type="checkbox" checked={flagOnly} onChange={(event) => setFlagOnly(event.target.checked)} /> Flagged only</label></div>
        {records.length ? <div className="table-scroll"><table>
          <thead><tr><th>Job</th><th>Expected</th><th>Received</th><th>Score</th><th>Status and reason</th></tr></thead>
          <tbody>{records.map((row) => <tr key={row.id}>
            <th>{row.platform} · #{row.id}</th><td>{money(row.expected)}</td><td>{money(row.actual)}</td>
            <td>{row.score.toFixed(3)}</td><td><strong>{row.flagged ? "Review" : "Normal"}</strong><small>{row.reason}</small></td>
          </tr>)}</tbody>
        </table></div> : <p className="empty">{data.records.length ? "No payouts match this filter." : "Record an actual payout for a job with an expected payout first."}</p>}</section>
    </>}
  </Layout>;
}

export function Prediction() {
  const [form, setForm] = useState({ platform: "Swiggy", period: "Evening", distance: 8, minutes: 34, costs: 45 });
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const field = (name) => ({ value: form[name], onChange: (event) => {
    setForm({ ...form, [name]: event.target.value }); setResult(null);
  } });

  return <Layout>
    <PageTitle title="Earnings prediction" description="Estimate net earnings for a planned trip from fictional training data." />
    <form className="panel" onSubmit={async (event) => {
      event.preventDefault(); setBusy(true); setError("");
      try { setResult((await predictEarnings(form)).data); }
      catch (failure) { setError(apiErrorMessage(failure)); }
      finally { setBusy(false); }
    }}>
      <fieldset disabled={busy}><legend>Planned trip</legend><div className="form-grid">
        <label>Platform<select {...field("platform")}>
          {["Uber", "Rapido", "Swiggy", "Zomato", "Blinkit", "Porter", "Other"].map((value) => <option key={value}>{value}</option>)}
        </select></label>
        <label>Time period<select {...field("period")}>
          {["Morning", "Afternoon", "Evening", "Night"].map((value) => <option key={value}>{value}</option>)}
        </select></label>
        <label>Distance (km)<input type="number" min=".1" max="200" step="any" required {...field("distance")} /></label>
        <label>Duration (min)<input type="number" min="1" max="360" step="any" required {...field("minutes")} /></label>
        <label>Estimated operating costs (₹)<input type="number" min="0" max="10000" step="any" required {...field("costs")} /></label>
      </div><button className="action">{busy ? "Estimating…" : "Predict net earnings"}</button></fieldset>
    </form>
    <Notice error>{error}</Notice>
    {result && <section className="panel"><h2>{result.method}</h2>
      <Metric label="Estimated net earnings" value={money(result.predicted_net)} />
      <Notice>{result.outside_training_range ? "Some inputs fall outside the synthetic training range. Treat this estimate with extra caution." : ""}</Notice>
      <Evaluation metrics={result.metrics} />
    </section>}
  </Layout>;
}
