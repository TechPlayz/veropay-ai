import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiErrorMessage } from "../api/client";
import { extractVehicleOcr } from "../api/ocr";
import { useAuth } from "../context/AuthContext";
import Navbar from "../components/layout/Navbar";
import { Notice, PageTitle } from "../components/WorkUI";

const vehicleFields = [["vehicle_make", "Make"], ["vehicle_model", "Model"], ["vehicle_year", "Year"],
  ["fuel_type", "Energy source"], ["mileage", "Efficiency (km/L, km/kg or km/kWh)"]];

export default function Signup() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ name: "", email: "", phone: "", password: "", confirm: "" });
  const [vehicle, setVehicle] = useState({});
  const [visible, setVisible] = useState(false);
  const [busy, setBusy] = useState("");
  const [notice, setNotice] = useState(null);
  const field = (name) => ({ value: form[name], onChange: (event) => setForm({ ...form, [name]: event.target.value }) });

  async function scan(event) {
    const file = event.target.files[0];
    event.target.value = "";
    if (!file) return;
    setBusy("ocr"); setNotice(null);
    try {
      const { data } = await extractVehicleOcr(file);
      const extracted = Object.fromEntries(Object.entries(data).filter(([, value]) => value != null));
      setVehicle((current) => ({ ...current, ...extracted }));
      setNotice({ text: Object.keys(extracted).length ? "Review extracted details below." : "No fields found. Enter details manually." });
    } catch (failure) { setNotice({ text: apiErrorMessage(failure, "Could not read the image."), error: true }); }
    finally { setBusy(""); }
  }

  async function submit(event) {
    event.preventDefault();
    if (form.password !== form.confirm) { setNotice({ text: "Passwords do not match.", error: true }); return; }
    const payload = new FormData();
    Object.entries(form).forEach(([key, value]) => { if (key !== "confirm") payload.append(key, value); });
    Object.entries(vehicle).forEach(([key, value]) => { if (value) payload.append(key, value); });
    setBusy("signup"); setNotice(null);
    try { await register(payload); navigate("/dashboard"); }
    catch (failure) { setNotice({ text: apiErrorMessage(failure, "Registration failed."), error: true }); }
    finally { setBusy(""); }
  }

  return <><Navbar /><main className="account-page account-wide glass">
    <PageTitle title="Create your account" description="Vehicle details are optional and can be updated later." />
    <Notice error={notice?.error}>{notice?.text}</Notice>
    <form className="stack" onSubmit={submit}>
      <fieldset className="panel" disabled={Boolean(busy)}><legend>Account details</legend>
        <div className="form-grid">
          <label>Name<input {...field("name")} required maxLength={120} autoComplete="name" /></label>
          <label>Email<input type="email" {...field("email")} required autoComplete="email" /></label>
          <label>Phone<input type="tel" {...field("phone")} required autoComplete="tel" /></label>
        </div>
        <div className="form-grid">
          <label>Password<input type={visible ? "text" : "password"} {...field("password")} minLength={8} maxLength={72} required autoComplete="new-password" /></label>
          <label>Confirm password<input type={visible ? "text" : "password"} {...field("confirm")} minLength={8} maxLength={72} required autoComplete="new-password" /></label>
        </div><label className="checkbox"><input type="checkbox" checked={visible} onChange={(event) => setVisible(event.target.checked)} />Show passwords</label>
      </fieldset>
      <fieldset className="panel" disabled={Boolean(busy)}><legend>Vehicle details</legend>
        <div className="action-row"><label className="action secondary upload-action">Scan RC image
          <input type="file" accept="image/png,image/jpeg,image/webp" onChange={scan} /></label>
          <small>{busy === "ocr" ? "Reading locally…" : "Optional local prefill. PNG, JPEG or WebP."}</small></div>
        <div className="form-grid">{vehicleFields.map(([key, label]) => <label key={key}>{label}
          {key === "fuel_type" ? <select value={vehicle[key] ?? ""}
            onChange={(event) => setVehicle({ ...vehicle, [key]: event.target.value })}>
            <option value="">Choose an energy source</option>
            {[...new Set(["Petrol", "Diesel", "CNG", "EV", vehicle[key]].filter(Boolean))].map((fuel) => <option key={fuel}>{fuel}</option>)}
          </select> : <input type={key === "vehicle_year" || key === "mileage" ? "number" : "text"}
            min={key === "vehicle_year" ? "1900" : ".01"} max={key === "vehicle_year" ? "2100" : "500"}
            step={key === "mileage" ? "any" : undefined} maxLength={100} value={vehicle[key] ?? ""}
            onChange={(event) => setVehicle({ ...vehicle, [key]: event.target.value })} />}
        </label>)}</div>
      </fieldset>
      <div className="action-row"><button className="action" disabled={Boolean(busy)}>{busy === "signup" ? "Creating account…" : "Create account"}</button>
        <Link to="/login">Already have an account?</Link></div>
    </form>
  </main></>;
}
