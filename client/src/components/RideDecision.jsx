import { useEffect, useState } from "react";
import { evaluateRideDecision } from "../api/work";
import { apiErrorMessage } from "../api/client";
import { Notice } from "./WorkUI";

const defaults = { profitability: 40, fairness: 25, pickup: 20, operating: 15 };
const labels = {
  profitability: "Net hourly profitability", fairness: "Fair compensation ratio",
  pickup: "Unpaid pickup efficiency", operating: "Operating cost efficiency",
};

export default function RideDecision({ rideId }) {
  const [weights, setWeights] = useState(defaults);
  const [applied, setApplied] = useState(defaults);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const controller = new AbortController();
    evaluateRideDecision(rideId, applied, controller.signal)
      .then(({ data }) => { if (!controller.signal.aborted) setResult(data); })
      .catch((failure) => { if (!controller.signal.aborted) setError(apiErrorMessage(failure)); })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [rideId, applied]);

  function apply(event) {
    event.preventDefault();
    if (Object.values(weights).every((value) => Number(value) === 0)) {
      setError("Give at least one criterion a positive weight.");
      return;
    }
    setLoading(true);
    setResult(null);
    setError("");
    setApplied({ ...weights });
  }

  return <section className="panel">
    <h2>Ride decision score</h2>
    <p>A weighted preference score separate from fairness. Effective weights exclude missing criteria.
      Profitability and fair compensation share up to 65% when an efficiency criterion is included.</p>
    <form onSubmit={apply}>
      <fieldset disabled={loading}>
        <div className="form-grid">{Object.entries(labels).map(([key, name]) => <label key={key}>{name} weight
          <input type="number" min="0" max="100" step="any" required value={weights[key]}
            onChange={(event) => setWeights({ ...weights, [key]: event.target.value })} />
        </label>)}</div>
        <button className="action secondary" type="submit">{loading ? "Calculating…" : "Apply weights"}</button>
      </fieldset>
    </form>
    <Notice error>{error}</Notice>
    {result && <>
      <p><strong>{result.score == null ? "Insufficient data" : `${result.score}/100 · ${result.assessment}`}</strong> · {result.explanation}</p>
      <div className="table-scroll"><table>
        <thead><tr><th>Criterion</th><th>Score / 100</th><th>Effective weight</th><th>Weighted points</th></tr></thead>
        <tbody>{result.criteria.map((item) => <tr key={item.key}>
          <th>{item.label}</th><td>{item.score ?? "Unknown"}</td><td>{item.weight}%</td><td>{item.contribution ?? "—"}</td>
        </tr>)}</tbody>
      </table></div>
    </>}
    <p className="help">Hourly profitability is relative to your saved target. Pickup efficiency uses the paid-distance share.
      Energy and maintenance efficiency uses a reference cost of ₹5/km.</p>
  </section>;
}
