import { useEffect, useId, useRef } from "react";
import { Link } from "react-router-dom";

export function PageTitle({ title, description, action }) {
  return <header className="page-title">
    <div><h1>{title}</h1>{description && <p>{description}</p>}</div>{action}
  </header>;
}

export function Metric({ label, value, detail }) {
  return <div className="metric"><span>{label}</span><strong>{value}</strong>{detail && <small>{detail}</small>}</div>;
}

export function Notice({ children, error = false }) {
  return children ? <p className={`notice${error ? " notice-error" : ""}`} role={error ? "alert" : "status"}>{children}</p> : null;
}

export function ActionLink({ to, children, secondary = false }) {
  return <Link className={secondary ? "action secondary" : "action"} to={to}>{children}</Link>;
}


export function WindowDialog({ title, busy, close, children }) {
  const dialog = useRef(null);
  const heading = useId();
  useEffect(() => {
    const element = dialog.current;
    element.showModal();
    return () => element.close();
  }, []);

  return <dialog ref={dialog} className="panel glass dialog-panel" aria-labelledby={heading}
    onCancel={(event) => { event.preventDefault(); if (!busy) close(); }}>
    <h2 id={heading}>{title}</h2>
    {children}
  </dialog>;
}
