import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Calculator, MapPin, ScanLine } from "lucide-react";
import Layout from "../components/layout/Layout";
import OperatingFields from "../components/OperatingFields";
import { fromProfile } from "../lib/operating";
import { Notice, PageTitle } from "../components/WorkUI";
import { useAuth } from "../context/AuthContext";
import { analyzeRide, lookupRoute } from "../api/analysis";
import { extractRideOcr } from "../api/ocr";
import { apiErrorMessage } from "../api/client";

const platforms = ["Uber", "Rapido", "Swiggy", "Zomato", "Blinkit", "Porter", "Other"];
const vehicles = ["Honda Activa 6G", "TVS Jupiter", "Suzuki Access 125", "Hero Splendor Plus", "Honda Shine", "Bajaj Pulsar 150"];

export default function AddRide() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [operating, setOperating] = useState(() => fromProfile(user));
  const [trip, setTrip] = useState({
    pickup: "", dropoff: "", city: "", platform: "Swiggy", vehicle_id: "1",
    offered_fare: "", distance_km: "", duration_minutes: "", traffic_level: "Medium", weather: "", fuel_price: 103,
  });
  const [busy, setBusy] = useState("");
  const [feedback, setFeedback] = useState(null);

  const change = (key, value) => setTrip((current) => ({ ...current, [key]: value }));
  const field = (key) => ({ value: trip[key], onChange: (event) => change(key, event.target.value) });

  async function perform(action, operation) {
    setFeedback(null);
    setBusy(action);
    try {
      await operation();
    } catch (error) {
      setFeedback({ text: apiErrorMessage(error), error: true });
    } finally {
      setBusy("");
    }
  }

  async function route() {
    if (trip.pickup.trim().length < 3 || trip.dropoff.trim().length < 3) {
      setFeedback({ text: "Enter a pickup and destination for lookup.", error: true });
      return;
    }
    await perform("route", async () => {
      const { data } = await lookupRoute(trip.pickup.trim(), trip.dropoff.trim());
      setTrip((current) => ({ ...current, distance_km: data.distance_km,
        duration_minutes: data.duration_minutes, weather: data.weather ?? "" }));
      setFeedback({ text: data.weather ? "Route and weather filled." : "Route filled. Choose weather manually." });
    });
  }

  async function scan(event) {
    const file = event.target.files[0];
    event.target.value = "";
    if (!file) return;
    await perform("ocr", async () => {
      const { data } = await extractRideOcr(file);
      setTrip((current) => ({ ...current, offered_fare: data.fare ?? current.offered_fare,
        distance_km: data.distance ?? current.distance_km, duration_minutes: data.duration ?? current.duration_minutes }));
      setFeedback({ text: Object.values(data).some((value) => value != null)
        ? "Review the extracted numbers before analyzing." : "No values were found. Enter the ride details manually." });
    });
  }

  async function submit(event) {
    event.preventDefault();
    await perform("analysis", async () => {
      const { data } = await analyzeRide({
        vehicle_id: Number(trip.vehicle_id), platform: trip.platform, city: trip.city.trim() || "Unspecified",
        offered_fare: Number(trip.offered_fare), distance_km: Number(trip.distance_km),
        duration_minutes: Number(trip.duration_minutes), traffic_level: trip.traffic_level,
        weather: trip.weather, fuel_price: Number(trip.fuel_price),
        operating,
      });
      navigate(`/ride-analysis/${data.id}`);
    });
  }

  return <Layout>
    <PageTitle title="Analyze a ride" description="Compare a fare offer with your operating costs and hourly target." />
    <Notice error={feedback?.error}>{feedback?.text}</Notice>
    <form onSubmit={submit} className="stack">
      <fieldset disabled={Boolean(busy)} className="panel">
        <legend><MapPin size={17} /> Optional route lookup</legend>
        <div className="form-grid">
          <label>Pickup area<input {...field("pickup")} maxLength={200} placeholder="Neighborhood or landmark" /></label>
          <label>Destination area<input {...field("dropoff")} maxLength={200} placeholder="Neighborhood or landmark" /></label>
        </div>
        <div className="action-row"><button type="button" className="action secondary" onClick={route}>
          {busy === "route" ? "Looking up…" : "Look up route"}</button>
          <small>Lookup shares the entered locations with OpenRouteService when configured.</small>
        </div>
      </fieldset>
      <fieldset disabled={Boolean(busy)} className="panel">
        <legend>Ride and fare</legend>
        <div className="action-row"><label className="action secondary upload-action"><ScanLine size={16} /> Read screenshot
          <input type="file" accept="image/png,image/jpeg,image/webp" onChange={scan} /></label>
          <small>Optional local OCR. Confirm all extracted values.</small></div>
        <div className="form-grid">
          <label>Platform<select {...field("platform")}>{platforms.map((value) => <option key={value}>{value}</option>)}</select></label>
          <label>City (optional)<input {...field("city")} minLength={2} maxLength={100} placeholder="City only" /></label>
          <label>Offered fare (₹)<input {...field("offered_fare")} type="number" min=".01" max="100000" step="any" required /></label>
          <label>Ride distance (km)<input {...field("distance_km")} type="number" min=".01" max="1000" step="any" required /></label>
          <label>Ride duration (min)<input {...field("duration_minutes")} type="number" min="1" max="1440" required /></label>
          <label>Traffic<select {...field("traffic_level")}>{["Low", "Medium", "High", "Very High"].map((level) => <option key={level}>{level}</option>)}</select></label>
          <label>Weather<select {...field("weather")} required><option value="">Choose a condition</option>
            {["Sunny", "Rain", "Storm", "Extreme Heat"].map((weather) => <option key={weather}>{weather}</option>)}</select></label>
          <label>Version 1 fuel price (₹/L)<input {...field("fuel_price")} type="number" min=".01" max="1000" step="any" required /></label>
          <label>Version 1 reference vehicle<select {...field("vehicle_id")}>
            {vehicles.map((model, index) => <option key={model} value={index + 1}>{model}</option>)}</select></label>
        </div>
      </fieldset>
      <fieldset disabled={Boolean(busy)} className="panel">
        <legend>Version 2 operating assumptions</legend>
        <OperatingFields value={operating} onChange={setOperating} />
      </fieldset>
      <div><button type="submit" className="action" disabled={Boolean(busy)}><Calculator size={17} />
        {busy === "analysis" ? "Analyzing…" : "Analyze offer"}
      </button></div>
    </form>
  </Layout>;
}
