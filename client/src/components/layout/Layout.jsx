import Navbar from "./Navbar";

export default function Layout({ children }) {
  return <><Navbar /><main className="workspace stack">{children}</main></>;
}
