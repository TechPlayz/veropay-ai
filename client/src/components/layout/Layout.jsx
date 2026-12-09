import Navbar from "./Navbar";

export default function Layout({ children }) {
  return <div className="app-shell">
    <a className="skip-link" href="#workspace-content">Skip to content</a>
    <Navbar workspace />
    <main id="workspace-content" tabIndex={-1} className="workspace glass stack">{children}</main>
  </div>;
}
