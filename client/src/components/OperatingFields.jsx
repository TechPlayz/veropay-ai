import { FUEL_DEFAULTS } from "../lib/operating";

export default function OperatingFields({ value, onChange, trip = false }) {
  const unit = FUEL_DEFAULTS[value.fuel_type].unit;
  const fields = [
    ...(trip ? [["offered_fare", "Offered fare (₹)", 0.01, 100000], ["distance_km", "Ride distance (km)", 0.01, 1000],
      ["duration_minutes", "Ride duration (min)", 0.01, 1440]] : []),
    ["energy_price", `Energy price (₹/${unit})`, 0, 1000], ["efficiency", `Efficiency (km/${unit})`, 0.01, 500],
    ["maintenance_per_km", "Maintenance (₹/km)", 0, 100],
    ["pickup_km", "Unpaid pickup (km)", 0, 300], ["pickup_minutes", "Pickup time (min)", 0, 600],
    ["waiting_minutes", "Waiting time (min)", 0, 600], ["tolls", "Tolls (₹)", 0, 10000],
    ["deduction_percent", "Platform deduction (%)", 0, 75], ["target_hourly", "Target hourly earnings (₹)", 0, 5000],
  ];
  return <div className="form-grid">
    <label>Energy source<select value={value.fuel_type} onChange={(event) => {
      const fuel_type = event.target.value;
      const { energy_price, efficiency } = FUEL_DEFAULTS[fuel_type];
      onChange({ ...value, fuel_type, energy_price, efficiency });
    }}>
      {Object.keys(FUEL_DEFAULTS).map((fuel) => <option key={fuel}>{fuel}</option>)}
    </select></label>
    {fields.map(([name, label, min, max]) => <label key={name}>{label}
      <input type="number" min={min} max={max} step="any" required value={value[name]}
        onChange={(event) => onChange({ ...value, [name]: event.target.value })} />
    </label>)}
  </div>;
}
