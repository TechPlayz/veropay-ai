import { ArrowRight, Calculator, ChartNoAxesCombined, ShieldCheck } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import Navbar from "../components/layout/Navbar";
import { ActionLink } from "../components/WorkUI";

const features = [
  [Calculator, "Analyze an offer", "Compare two fairness models using energy, pickup, waiting time and your hourly target."],
  [ChartNoAxesCombined, "Reconcile earnings", "Track completed rides, expected payments and amounts received."],
  [ShieldCheck, "Plan and review", "Compare shift schedules, simulate costs and inspect unusual payouts."],
];

export default function Home() {
  const { user } = useAuth();
  return <><Navbar /><main className="home public-content">
    <section className="home-hero">
      <div className="home-intro glass">
        <p className="eyebrow">Gig earnings intelligence</p>
        <h1>Know what each ride is worth.</h1>
        <p>Compare an offer with the cost of doing the work. Record what you received and see where the numbers differ.</p>
        <div className="action-row">
          <ActionLink to={user ? "/dashboard" : "/signup"}>{user ? "Open dashboard" : "Create an account"} <ArrowRight size={17} aria-hidden="true" /></ActionLink>
          {!user && <ActionLink secondary to="/login">Sign in</ActionLink>}
        </div>
      </div>
    </section>
    <div className="home-features glass">{features.map(([Icon, title, description]) => <section key={title}>
      <Icon size={20} strokeWidth={1.65} aria-hidden="true" />
      <div><h2>{title}</h2><p>{description}</p></div>
    </section>)}</div>
    <footer>Originally built for SYNAPTRIX 2026 by RUNTIME ERRORS · Akshay KS, Shamanth S Ulloor, Pratham Praveen Prabhu</footer>
  </main></>;
}
