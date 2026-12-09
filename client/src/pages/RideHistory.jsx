import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Layout from "../components/layout/Layout";
import { ActionLink, Notice, PageTitle, WindowDialog } from "../components/WorkUI";
import { money, percent } from "../lib/display";
import { deleteJob, getJobs } from "../api/jobs";
import { updatePayout } from "../api/work";
import { apiErrorMessage } from "../api/client";

export default function RideHistory() {
  const [jobs, setJobs] = useState(null);
  const [search, setSearch] = useState("");
  const [fairness, setFairness] = useState("");
  const [edit, setEdit] = useState(null);
  const [removeId, setRemoveId] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    getJobs().then(({ data }) => { if (active) setJobs(data); })
      .catch((err) => { if (active) setError(apiErrorMessage(err)); });
    return () => { active = false; };
  }, []);

  async function change(operation) {
    setError("");
    setBusy(true);
    try {
      await operation();
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  const filtered = jobs?.filter((job) => {
    const score = job.fairness_score;
    const category = score == null ? "unscored" : score < 80 ? "review" : "fair";
    return job.platform.toLowerCase().includes(search.trim().toLowerCase()) && (!fairness || category === fairness);
  });
  return <Layout>
    <PageTitle title="Ride history" description="Completed jobs and the payments you recorded."
      action={<ActionLink to="/add-ride">Analyze ride</ActionLink>} />
    <Notice error={Boolean(error)}>{(!edit && !removeId && error) || (!jobs && !error ? "Loading history…" : "")}</Notice>
    <section className="panel">
      <div className="panel-header"><h2>Completed jobs</h2><label>Filter by platform
        <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search platform" />
      </label><label>Fairness<select value={fairness} onChange={(event) => setFairness(event.target.value)}>
        <option value="">All scores</option><option value="review">Below 80</option>
        <option value="fair">80 or higher</option><option value="unscored">Unscored</option>
      </select></label></div>
      {filtered?.length ? <div className="table-scroll"><table>
        <thead><tr><th>Platform / date</th><th>Fare</th><th>Fairness</th><th>Expected payout</th><th>Received</th><th>Payout difference</th><th>Actions</th></tr></thead>
        <tbody>{filtered.map((job) => <tr key={job.id}>
          <th>{job.analysis_id ? <Link to={`/ride-analysis/${job.analysis_id}`}>{job.platform}</Link> : job.platform}
            <small>{job.ride_date || job.created_at.slice(0, 10)}</small></th>
          <td>{money(job.fare)}</td><td>{percent(job.fairness_score)}</td><td>{money(job.expected_payout)}</td>
          <td>{job.actual_payout == null ? "Unrecorded" : money(job.actual_payout)}</td>
          <td>{job.actual_payout == null || job.expected_payout == null ? "—" : money(job.actual_payout - job.expected_payout)}</td>
          <td><div className="table-actions">
            <button className="action secondary" disabled={busy} onClick={() => {
              setError(""); setRemoveId(null); setEdit({ id: job.id, value: job.actual_payout ?? "" });
            }}>Payout</button>
            <button className="action secondary" disabled={busy} onClick={() => { setError(""); setEdit(null); setRemoveId(job.id); }}>Delete</button>
          </div></td>
        </tr>)}</tbody>
      </table></div> : filtered && <p className="empty">{search || fairness ? "No matching jobs." : "Save a completed ride from its analysis to add it to History."}</p>}
    </section>
    {edit && <WindowDialog title="Record received payout" busy={busy} close={() => setEdit(null)}>
      <form className="stack" onSubmit={(event) => {
      event.preventDefault();
      change(async () => {
        const { data } = await updatePayout(edit.id, edit.value === "" ? null : Number(edit.value));
        setJobs((current) => current.map((job) => job.id === edit.id ? data : job));
        setEdit(null);
      });
    }}>
      <Notice error>{error}</Notice>
      <label>Amount received (₹)<input type="number" value={edit.value} onChange={(event) => setEdit({ ...edit, value: event.target.value })}
        min="0" max="100000" step=".01" placeholder="Leave blank to mark unrecorded" autoFocus /></label>
      <div className="action-row"><button className="action" disabled={busy}>Save payout</button>
        <button type="button" className="action secondary" disabled={busy} onClick={() => setEdit(null)}>Cancel</button></div>
      </form>
    </WindowDialog>}
    {removeId && <WindowDialog title="Delete this completed job?" busy={busy} close={() => setRemoveId(null)}>
      <Notice error>{error}</Notice>
      <p>Its payout will be removed from earnings totals. The original analysis will remain available.</p>
      <div className="action-row"><button className="action danger" disabled={busy} onClick={() => change(async () => {
        await deleteJob(removeId);
        setJobs((current) => current.filter((job) => job.id !== removeId)); setRemoveId(null);
      })}>Delete job</button>
        <button className="action secondary" disabled={busy} onClick={() => setRemoveId(null)}>Cancel</button></div>
    </WindowDialog>}
  </Layout>;
}
