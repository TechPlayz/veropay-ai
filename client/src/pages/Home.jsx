import { ArrowUpRight, Calculator, ChartNoAxesCombined, ShieldCheck } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import Navbar from "../components/layout/Navbar";
import { ActionLink } from "../components/WorkUI";

const features = [
  [Calculator, "Understand each offer", "Compare a fare with your fuel or energy, unpaid pickup, waiting time and hourly target."],
  [ChartNoAxesCombined, "Track what you received", "Save completed jobs, record payouts and compare earnings across platforms."],
  [ShieldCheck, "Review unusual payouts", "See which payments merit a closer look and explore what-if scenarios before accepting work."],
];

export default function Home() {
  const { user } = useAuth();
  return <><Navbar /><main className="workspace home">
    <section className="home-hero"><div>
      <p className="eyebrow">Earnings intelligence for gig work</p>
      <h1>Know what each ride is worth.</h1>
      <p>Compare offers against your real operating assumptions, then track the money you actually receive.</p>
      <div className="action-row">
        <ActionLink to={user ? "/dashboard" : "/signup"}>{user ? "Open dashboard" : "Create an account"} <ArrowUpRight size={17} /></ActionLink>
        {!user && <ActionLink secondary to="/login">Sign in</ActionLink>}
      </div>
    </div><div className="home-calc panel">
      <h2>From offer to received payout</h2>
      <ol><li>Analyze a fare against two fairness models.</li>
        <li>Record the trip when you complete it.</li><li>Compare expected and received payouts.</li></ol>
    </div></section>
    <div className="home-features">{features.map(([Icon, title, description]) => <section className="panel" key={title}>
      <Icon size={21} /><h2>{title}</h2><p>{description}</p>
    </section>)}</div>
    <footer>Originally built for SYNAPTRIX 2026 by RUNTIME ERRORS · Akshay KS, Shamanth S Ulloor, Pratham Praveen Prabhu</footer>
  </main></>;
}
