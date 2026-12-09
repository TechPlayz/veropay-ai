export default function EarningsHealth({ report }) {
  return <section className="panel">
    <h2>Earnings Health Index</h2>
    <p><strong>{report.score == null ? "Insufficient data" : `${report.score}/100`}</strong> · {report.coverage}% weight coverage · {report.paid_count} of {report.job_count} payouts recorded</p>
    <p>A descriptive indicator for the selected jobs. It is not a credit score or a validated financial assessment.</p>
    <div className="table-scroll"><table>
      <thead><tr><th>Component</th><th>Score</th><th>Base weight</th><th>Data coverage</th></tr></thead>
      <tbody>{report.components.map((item) => <tr key={item.name}><th>{item.name}</th>
        <td>{item.score == null ? "Unknown" : <div className="action-row">
          <progress className="w-20 accent-emerald-700" aria-label={item.name} value={item.score} max={100} /> {item.score}
        </div>}</td>
        <td>{item.weight}%</td><td>{item.sample} / {item.eligible} {item.unit}</td>
      </tr>)}</tbody>
    </table></div>
    {report.suggestions.map((item) => <p className="help" key={item}>{item}</p>)}
  </section>;
}
