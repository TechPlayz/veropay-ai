import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { apiErrorMessage } from "../api/client";
import { useAuth } from "../context/AuthContext";
import Navbar from "../components/layout/Navbar";
import { Notice, PageTitle } from "../components/WorkUI";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [visible, setVisible] = useState(false);
  const [searchParams] = useSearchParams();
  const [error, setError] = useState(() => searchParams.get("session") === "expired" ? "Your session expired. Sign in again." : "");
  const [busy, setBusy] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  return <><Navbar /><main className="account-page glass">
    <PageTitle title="Sign in" description="Continue to your earnings workspace." />
    <form className="panel stack" onSubmit={async (event) => {
      event.preventDefault(); setBusy(true); setError("");
      try { await login(email, password); navigate("/dashboard"); }
      catch (failure) { setError(apiErrorMessage(failure, "Sign-in failed.")); }
      finally { setBusy(false); }
    }}>
      <Notice error>{error}</Notice>
      <label>Email<input required type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} /></label>
      <label>Password<input required type={visible ? "text" : "password"} autoComplete="current-password"
        value={password} onChange={(event) => setPassword(event.target.value)} /></label>
      <label className="checkbox"><input type="checkbox" checked={visible} onChange={(event) => setVisible(event.target.checked)} />Show password</label>
      <button className="action" disabled={busy}>{busy ? "Signing in…" : "Sign in"}</button>
      <p>New to VeroPay? <Link to="/signup">Create an account</Link></p>
    </form>
  </main></>;
}
