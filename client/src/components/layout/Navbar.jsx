import { useEffect, useId, useRef, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import {
  BarChart3, Calculator, CalendarClock, ClipboardList, FlaskConical, Gauge, LogOut,
  Menu, MessageCircle, ShieldCheck, Sliders, UserRound, X,
} from "lucide-react";
import { useAuth } from "../../context/AuthContext";

const groups = [
  ["Overview", [["/dashboard", "Dashboard", BarChart3]]],
  ["Ride management", [
    ["/add-ride", "Analyze Ride", Calculator],
    ["/history", "Ride History", ClipboardList],
  ]],
  ["Financial intelligence", [
    ["/anomalies", "Payment Anomalies", ShieldCheck],
    ["/prediction", "Earnings Prediction", Gauge],
  ]],
  ["Algorithms", [
    ["/simulator", "What-If Simulator", Sliders],
    ["/shift-planner", "Shift Planner", CalendarClock],
    ["/algorithm-lab", "Algorithm Lab", FlaskConical],
  ]],
  ["Account", [
    ["/chat", "AI Assistant", MessageCircle],
    ["/profile", "Profile & Vehicle", UserRound],
  ]],
];

function Wordmark() {
  return <Link to="/" className="wordmark">
    <span className="brand-icon" aria-hidden="true">V</span>
    <span>VeroPay <span className="wordmark-version">AI 2.0</span></span>
  </Link>;
}

function Destinations({ current, pathname, close }) {
  return <nav className="rail-nav" aria-label="Workspace">
    {groups.map(([group, links]) => <section className="rail-group" key={group}>
      <h2>{group}</h2>
      {links.map(([to, label, Icon]) => <Link key={to} to={to} onClick={close}
        className={current === to ? "rail-link active" : "rail-link"}
        aria-current={pathname === to ? "page" : current === to ? "location" : undefined}>
        <Icon size={16} strokeWidth={1.7} aria-hidden="true" /><span>{label}</span>
      </Link>)}
    </section>)}
  </nav>;
}

export default function Navbar({ workspace = false }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const { pathname } = useLocation();
  const dialog = useRef(null);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const drawerId = useId();
  const headingId = useId();
  const current = pathname === "/analysis" || pathname.startsWith("/ride-analysis/") ? "/add-ride" : pathname;
  const section = groups.find(([, links]) => links.some(([to]) => to === current))?.[0] ?? "Workspace";

  useEffect(() => {
    if (!workspace) return;
    const desktop = window.matchMedia("(min-width: 861px)");
    const closeOnDesktop = (event) => {
      if (event.matches) dialog.current?.close();
    };
    desktop.addEventListener("change", closeOnDesktop);
    return () => desktop.removeEventListener("change", closeOnDesktop);
  }, [workspace]);

  function closeDrawer() {
    dialog.current?.close();
  }

  return <>
    {workspace && user && <aside className="app-rail glass">
      <div className="rail-brand"><Wordmark /></div>
      <Destinations current={current} pathname={pathname} />
    </aside>}
    <header className={workspace ? "app-toolbar glass" : "app-toolbar public-toolbar glass"}>
      <div className="toolbar-start">
        {user && <button type="button" className="action secondary menu-trigger" aria-label="Open navigation"
          aria-haspopup="dialog" aria-expanded={drawerOpen} aria-controls={drawerId} onClick={() => {
            dialog.current?.showModal();
            setDrawerOpen(true);
          }}>
          <Menu size={18} aria-hidden="true" />
        </button>}
        {workspace ? <span className="toolbar-context"><span>Workspace</span><span aria-hidden="true">/</span>{section}</span> : <Wordmark />}
      </div>
      <div className="nav-account">
        {user?.is_demo && <span className="demo-label">Synthetic demo</span>}
        {user && <button type="button" className="action secondary sign-out" onClick={() => { logout(); navigate("/login"); }}>
          <LogOut size={15} aria-hidden="true" /><span>Sign out</span></button>}
      </div>
    </header>
    {user && <dialog id={drawerId} ref={dialog} className="navigation-drawer glass" aria-labelledby={headingId}
      onClose={() => setDrawerOpen(false)} onClick={(event) => {
        if (event.target !== event.currentTarget) return;
        const bounds = event.currentTarget.getBoundingClientRect();
        if (event.clientX < bounds.left || event.clientX > bounds.right) closeDrawer();
      }}>
      <div className="drawer-header">
        <h2 id={headingId}>Workspace navigation</h2>
        <button type="button" className="action secondary" onClick={closeDrawer} aria-label="Close navigation">
          <X size={18} aria-hidden="true" />
        </button>
      </div>
      <Destinations current={current} pathname={pathname} close={closeDrawer} />
    </dialog>}
  </>;
}
