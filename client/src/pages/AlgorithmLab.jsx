import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Scatter, ScatterChart, Tooltip, XAxis, YAxis } from "recharts";
import Layout from "../components/layout/Layout";
import { Metric, Notice, PageTitle } from "../components/WorkUI";
import { apiErrorMessage } from "../api/client";
import { getAlgorithmLab } from "../api/work";
import { money, percent } from "../lib/display";
import { axisTick, gridStroke, tooltipTheme } from "../lib/chartTheme";

const modelColor = "var(--chart-teal)";
const baselineColor = "var(--chart-baseline)";

function Comparison({ title, data, domain, format, model }) {
  return <section className="panel chart"><h2>{title}</h2>
    <div className="chart-space"><ResponsiveContainer width="100%" height="100%">
      <BarChart data={data}>
        <CartesianGrid vertical={false} stroke={gridStroke} />
        <XAxis dataKey="label" tick={axisTick} tickLine={false} axisLine={{ stroke: gridStroke }} />
        <YAxis domain={domain} width={46} tick={axisTick} tickLine={false} axisLine={{ stroke: gridStroke }} />
        <Tooltip {...tooltipTheme} cursor={{ fill: "#8abed214", stroke: gridStroke }} formatter={(value) => format(value)} />
        <Legend />
        <Bar name="Statistical baseline" dataKey="baseline" fill={baselineColor} isAnimationActive={false} />
        {model && <Bar name={model} dataKey="model" fill={modelColor} isAnimationActive={false} />}
      </BarChart>
    </ResponsiveContainer></div>
  </section>;
}

function Confusion({ metrics, title }) {
  return <section className="panel"><h2>{title}</h2>
    <div className="table-scroll"><table>
      <thead><tr><th>Actual class</th><th>Flagged</th><th>Normal</th></tr></thead>
      <tbody><tr><th>Injected anomaly</th><td>{metrics.tp}</td><td>{metrics.fn}</td></tr>
        <tr><th>Normal</th><td>{metrics.fp}</td><td>{metrics.tn}</td></tr></tbody>
    </table></div>
  </section>;
}

export default function AlgorithmLab() {
  const [lab, setLab] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    getAlgorithmLab().then(({ data }) => { if (active) setLab(data); })
      .catch((failure) => { if (active) setError(apiErrorMessage(failure)); });
    return () => { active = false; };
  }, []);

  const measures = [["precision", "Precision"], ["recall", "Recall"], ["f1", "F1"], ["mae", "MAE"], ["rmse", "RMSE"], ["r2", "R²"]];
  const row = ([key, label]) => ({ label, baseline: lab.baseline[key], model: lab.model?.[key] });
  function format(key, value) {
    if (value == null) return "Unavailable";
    if (key === "mae" || key === "rmse") return money(value);
    return key === "r2" ? value.toFixed(4) : percent(value * 100);
  }

  return <Layout>
    <PageTitle title="Algorithm lab" description="Compare earnings algorithms on the same independent synthetic holdout." />
    <Notice error={Boolean(error)}>{error || (!lab && "Loading the synthetic evaluation…")}</Notice>
    {lab && <>
      <div className="metric-grid">
        <Metric label="Fictional records" value={lab.training_count + lab.evaluation_count} />
        <Metric label="Training samples" value={lab.training_count} />
        <Metric label="Evaluation samples" value={lab.evaluation_count} />
        <Metric label="Injected holdout anomalies" value={lab.injected_count} />
      </div>
      {!lab.model && <Notice>scikit-learn is unavailable in this runtime. Only the measured percentile threshold and segment-average baselines are shown.</Notice>}
      <div className="two-grid">
        <Comparison title="Anomaly detection" data={measures.slice(0, 3).map(row)} domain={[0, 1]}
          format={(value) => percent(value * 100)} model={lab.model && "Isolation Forest"} />
        <Comparison title="Regression error (₹)" data={measures.slice(3, 5).map(row)}
          format={money} model={lab.model && "Linear Regression"} />
      </div>
      <section className="panel"><h2>Measured holdout results</h2>
        <div className="table-scroll"><table>
          <thead><tr><th>Metric</th><th>Statistical baseline</th><th>Isolation Forest / Linear Regression</th></tr></thead>
          <tbody>{measures.map(([key, label]) => <tr key={key}><th>{label}</th>
            <td>{format(key, lab.baseline[key])}</td><td>{format(key, lab.model?.[key])}</td>
          </tr>)}</tbody>
        </table></div>
      </section>
      <div className="two-grid">
        <Confusion title="Percentile threshold confusion matrix" metrics={lab.baseline} />
        {lab.model && <Confusion title="Isolation Forest confusion matrix" metrics={lab.model} />}
      </div>
      <section className="panel chart"><h2>Actual versus predicted net earnings (₹)</h2>
        <p>Horizontal axis is actual net earnings. Vertical axis is the prediction.</p>
        <div className="chart-space"><ResponsiveContainer width="100%" height="100%">
          <ScatterChart>
            <CartesianGrid stroke={gridStroke} />
            <XAxis type="number" dataKey="actual" name="Actual net" domain={["auto", "auto"]} tick={axisTick} tickLine={false} axisLine={{ stroke: gridStroke }} />
            <YAxis type="number" dataKey="predicted" name="Predicted net" domain={["auto", "auto"]} width={46} tick={axisTick} tickLine={false} axisLine={{ stroke: gridStroke }} />
            <Tooltip {...tooltipTheme} cursor={{ fill: "#8abed214", stroke: gridStroke }} formatter={money} /><Legend />
            <Scatter name="Segment average" data={lab.points.map((point) => ({ actual: point.actual, predicted: point.baseline }))}
              fill={baselineColor} fillOpacity={0.62} isAnimationActive={false} />
            {lab.model && <Scatter name="Linear Regression" data={lab.points.map((point) => ({ actual: point.actual, predicted: point.model }))}
              fill={modelColor} fillOpacity={0.62} isAnimationActive={false} />}
          </ScatterChart>
        </ResponsiveContainer></div>
      </section>
      <section className="panel"><h2>Features and assumptions</h2>
        <p><strong>Anomaly detection.</strong> Isolation Forest isolates unusual residual patterns. Features are signed
          payout gap relative to expectation, absolute relative gap, and payout gap per hour. The baseline uses a
          training-set percentile of the absolute relative gap.</p>
        <p><strong>Earnings prediction.</strong> Linear Regression fits net earnings using distance, duration, planned costs,
          platform and time period. The baseline scales the historical gross rate for the platform and period, then subtracts costs.</p>
        <p>The holdout uses a separate fixed random seed. Injected payout deviations and the synthetic fare formula
          simplify real work conditions. These metrics have no real-world validation and use no private records.</p>
      </section>
    </>}
  </Layout>;
}
