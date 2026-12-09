import { useState } from "react";
import Layout from "../components/layout/Layout";
import { Notice, PageTitle } from "../components/WorkUI";
import { useAuth } from "../context/AuthContext";
import { apiErrorMessage } from "../api/client";
import { updateVehicle } from "../api/work";

export default function Profile() {
  const { user, refreshProfile } = useAuth();
  const [vehicle, setVehicle] = useState(() => Object.fromEntries(
    ["vehicle_make", "vehicle_model", "vehicle_year", "fuel_type", "mileage"].map((key) => [key, user[key] ?? ""]),
  ));
  const [notice, setNotice] = useState(null);
  const [busy, setBusy] = useState(false);
  const field = (name) => ({ value: vehicle[name], onChange: (event) => setVehicle({ ...vehicle, [name]: event.target.value }) });
  return <Layout>
    <PageTitle title="Profile and vehicle" description="Set defaults for future Version 2 analyses." />
    <section className="panel"><h2>Account</h2><p>{user.name} · {user.email}</p></section>
    <form className="panel" onSubmit={async (event) => {
      event.preventDefault(); setBusy(true);
      try {
        const { data } = await updateVehicle(Object.fromEntries(Object.entries(vehicle).map(([key, value]) => [key, value || null])));
        refreshProfile(data); setNotice({ text: "Vehicle settings saved." });
      } catch (failure) { setNotice({ text: apiErrorMessage(failure), error: true }); }
      finally { setBusy(false); }
    }}>
      <h2>Vehicle settings</h2>
      <fieldset disabled={busy}><div className="form-grid">
        <label>Make<input maxLength={100} {...field("vehicle_make")} /></label>
        <label>Model<input maxLength={100} {...field("vehicle_model")} /></label>
        <label>Year<input type="number" min="1900" max="2100" {...field("vehicle_year")} /></label>
        <label>Energy source<select {...field("fuel_type")}><option value="">Not set</option>
          {vehicle.fuel_type && !["Petrol", "Diesel", "CNG", "EV"].includes(vehicle.fuel_type) &&
            <option>{vehicle.fuel_type}</option>}
          {["Petrol", "Diesel", "CNG", "EV"].map((fuel) => <option key={fuel}>{fuel}</option>)}
        </select></label>
        <label>Efficiency (km/{vehicle.fuel_type === "EV" ? "kWh" : vehicle.fuel_type === "CNG" ? "kg" : "L"})
          <input type="number" step="any" min=".01" max="500" {...field("mileage")} /></label>
      </div><button className="action">{busy ? "Saving…" : "Save vehicle settings"}</button></fieldset>
    </form>
    <Notice error={notice?.error}>{notice?.text}</Notice>
  </Layout>;
}
