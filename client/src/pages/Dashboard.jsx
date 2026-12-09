import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import Layout from "../components/layout/Layout";
import EarningsHealth from "../components/EarningsHealth";
import { ActionLink, Metric, Notice, PageTitle } from "../components/WorkUI";
import { money, percent } from "../lib/display";
import { apiErrorMessage } from "../api/client";
import { getDashboardData } from "../api/work";

function Chart({ title, points, line = false, count = false }) {
  const hasData = points.length && (!count || points.some((point) => point.amount));
  const ChartType = line ? LineChart : BarChart;
  return <section className="panel chart">
    <h2>{title}</h2>
    {hasData ? <div className="chart-space"><ResponsiveContainer width="100%" height="100%">
      <ChartType data={points} margin={{ top: 10, right: 12, bottom: 8, left: 0 }}>
        <CartesianGrid vertical={false} stroke="#e2e8f0" />
        <XAxis dataKey="label" tick={{ fontSize: 11 }} minTickGap={12} />
        <YAxis tick={{ fontSize: 11 }} allowDecimals={!count} width={46} />
        <Tooltip formatter={(value) => [count ? value : money(value), count ? "Jobs" : "Received"]} />
        {line ? <Line dataKey="amount" stroke="#047857" strokeWidth={2.5} dot={{ r: 3 }} isAnimationActive={false} />
          : <Bar dataKey="amount" fill="#13816d" radius={[4, 4, 0, 0]} isAnimationActive={false} />}
      </ChartType>
    </ResponsiveContainer></div> : <p className="empty">No {count ? "scored jobs" : "recorded payouts"} for this selection.</p>}
  </section>;
}

export default function Dashboard() {
  const [filters, setFilters] = useState({ start: "", end: "", platform: "" });
  const [period, setPeriod] = useState("daily");
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    const parameters = Object.fromEntries(Object.entries(filters).filter(([, value]) => value));
    getDashboardData(parameters).then(({ data }) => {
      if (active) { setStats(data); setError(""); }
    }).catch((err) => {
      if (active) setError(apiErrorMessage(err));
    }).finally(() => {
      if (active) setLoading(false);
    });
    return () => { active = false; };
  }, [filters]);

  function filter(name, value) {
    setLoading(true);
    setFilters((current) => ({ ...current, [name]: value }));
  }

  return <Layout>
    <PageTitle title="Earnings dashboard" description="Track completed jobs, received payouts and estimated costs."
      action={<ActionLink to="/add-ride">Analyze ride</ActionLink>} />
    <section className="panel filters" aria-label="Dashboard filters">
      <label>From<input type="date" value={filters.start} onChange={(event) => filter("start", event.target.value)} /></label>
      <label>To<input type="date" value={filters.end} onChange={(event) => filter("end", event.target.value)} /></label>
      <label>Platform<select value={filters.platform} onChange={(event) => filter("platform", event.target.value)}>
        <option value="">All platforms</option>{stats?.platform_options.map((name) => <option key={name}>{name}</option>)}
      </select></label>
      <button className="action secondary" onClick={() => { setLoading(true); setFilters({ start: "", end: "", platform: "" }); }}>Reset filters</button>
    </section>
    <Notice error={Boolean(error)}>{loading ? "Loading earnings…" : error}</Notice>
    {stats && !loading && !error && <>
      <div className="metric-grid">
        <Metric label="Gross received" value={money(stats.gross_earnings)} detail={`${stats.paid_count} jobs with payout recorded`} />
        <Metric label="Estimated net received" value={money(stats.net_earnings)} detail={`${stats.net_count} paid jobs with known costs`} />
        <Metric label="Known operating expenses" value={stats.cost_count ? money(stats.expenses) : "—"} detail={`${stats.cost_count} jobs with cost estimates`} />
        <Metric label="Average fairness" value={percent(stats.average_fairness)} detail={`${stats.scored_count} scored jobs`} />
        <Metric label="Estimated compensation gaps" value={money(stats.potential_lost_earnings)} detail="Offer versus fair-fare estimate" />
        <Metric label="Completed jobs" value={stats.completed_count} detail={`${stats.completed_count - stats.paid_count} awaiting recorded payout`} />
      </div>
      {stats.earnings_health && <EarningsHealth report={stats.earnings_health} />}
      <div className="panel-header"><h2>Received earnings trend</h2>
        <div className="toggle">{["daily", "weekly"].map((item) => <button key={item} type="button" aria-pressed={period === item}
          onClick={() => setPeriod(item)}>{item === "daily" ? "Daily" : "Weekly"}</button>)}</div></div>
      <Chart title={period === "daily" ? "By work date" : "By week starting Monday"} points={stats[period]} line />
      <div className="two-grid">
        <Chart title="Received earnings by platform" points={stats.platforms} />
        <Chart title="Fairness score distribution" points={stats.fairness_distribution} count />
      </div>
      <section className="panel">
        <h2>Recent ride analyses</h2>
        <p>Date filters here use the day the analysis was created.</p>
        {stats.recent_analyses.length ? <div className="table-scroll"><table>
          <thead><tr><th>Ride</th><th>Offer</th><th>Fairness</th><th>Status</th></tr></thead>
          <tbody>{stats.recent_analyses.map((ride) => <tr key={ride.id}>
            <th><Link to={`/ride-analysis/${ride.id}`}>{ride.platform} · #{ride.id}</Link></th>
            <td>{money(ride.offered_fare)}</td><td>{percent(ride.fairness_score)}</td>
            <td>{ride.job_id ? "Completed" : "Analyzed offer"}</td>
          </tr>)}</tbody>
        </table></div> : <p className="empty">No analyses yet. Analyze an offer to get started.</p>}
      </section>
    </>}
  </Layout>;
}
