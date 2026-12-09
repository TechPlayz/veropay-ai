import { useState } from "react";
import Layout from "../components/layout/Layout";
import OperatingFields from "../components/OperatingFields";
import { fromProfile } from "../lib/operating";
import { Notice, PageTitle } from "../components/WorkUI";
import { money } from "../lib/display";
import { useAuth } from "../context/AuthContext";
import { compareScenarios } from "../api/work";
import { apiErrorMessage } from "../api/client";

export default function Simulator() {
  const { user } = useAuth();
  const [baseline, setBaseline] = useState(() => ({ ...fromProfile(user), offered_fare: 220, distance_km: 10,
    duration_minutes: 32, pickup_km: 2, pickup_minutes: 6, waiting_minutes: 4 }));
  const [modified, setModified] = useState(() => ({ ...baseline, target_hourly: 220, waiting_minutes: 12 }));
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function calculate(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const { data } = await compareScenarios(baseline, modified);
      setResult(data);
    } catch (failure) {
      setError(apiErrorMessage(failure));
    } finally {
      setBusy(false);
    }
  }

  return <Layout>
    <PageTitle title="What-if simulator" description="Compare two editable scenarios using the Version 2 fairness calculation." />
    <form onSubmit={calculate} className="stack">
      <div className="two-grid">
        <fieldset className="panel" disabled={busy}><legend>Baseline</legend>
          <OperatingFields value={baseline} onChange={(value) => { setBaseline(value); setResult(null); }} trip />
        </fieldset>
        <fieldset className="panel" disabled={busy}><legend>Modified scenario</legend>
          <OperatingFields value={modified} onChange={(value) => { setModified(value); setResult(null); }} trip />
        </fieldset>
      </div>
      <div className="action-row"><button className="action" disabled={busy}>{busy ? "Calculating…" : "Compare scenarios"}</button>
        <button type="button" className="action secondary" disabled={busy} onClick={() => { setModified({ ...baseline }); setResult(null); }}>Copy baseline to modified</button></div>
    </form>
    <Notice error>{error}</Notice>
    {result && <section className="panel"><h2>Simulation results</h2>
      <div className="table-scroll"><table><thead><tr><th>Estimate</th><th>Baseline</th><th>Modified</th><th>Change</th></tr></thead>
        <tbody>{[["Operating expenses", "operating_cost"], ["Net earnings", "net_earnings"], ["Net per hour", "net_hourly"],
          ["Fair compensation", "fair_compensation"]].map(([label, key]) =>
          <tr key={key}><th>{label}</th><td>{money(result.baseline[key])}</td><td>{money(result.modified[key])}</td>
            <td>{money(result.modified[key] - result.baseline[key])}</td></tr>)}</tbody>
      </table></div><p>Simulations are estimates and do not create jobs or payment records.</p>
    </section>}
  </Layout>;
}
