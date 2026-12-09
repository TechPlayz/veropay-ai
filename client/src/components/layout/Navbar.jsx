import { Link, NavLink, useNavigate } from "react-router-dom";
import { BarChart3, Calculator, CalendarClock, ClipboardList, FlaskConical, Gauge, LogOut, MessageCircle, ShieldCheck, Sliders, UserRound, Waypoints } from "lucide-react";
import { useAuth } from "../../context/AuthContext";

const links = [
  ["/dashboard", "Dashboard", BarChart3], ["/add-ride", "Analyze Ride", Calculator],
  ["/history", "Ride History", ClipboardList], ["/anomalies", "Payment Anomalies", ShieldCheck],
  ["/prediction", "Earnings Prediction", Gauge], ["/simulator", "What-If Simulator", Sliders],
  ["/shift-planner", "Shift Planner", CalendarClock], ["/algorithm-lab", "Algorithm Lab", FlaskConical],
  ["/chat", "AI Assistant", MessageCircle], ["/profile", "Profile & Vehicle", UserRound],
];

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  return <header className="app-nav">
    <div className="nav-top">
      <Link to="/" className="wordmark"><span><Waypoints size={19} /></span>VeroPay<span className="wordmark-version">2.0</span></Link>
      <div className="nav-account">
        {user?.is_demo && <span className="demo-label">Synthetic demo</span>}
        {user && <button type="button" className="action secondary" onClick={() => { logout(); navigate("/login"); }}>
          <LogOut size={15} /> Sign out</button>}
      </div>
    </div>
    {user && <nav className="nav-links" aria-label="Workspace">{links.map(([to, label, Icon]) => (
      <NavLink key={to} to={to}><Icon size={15} />{label}</NavLink>
    ))}</nav>}
  </header>;
}
