export const FUEL_DEFAULTS = {
  Petrol: { energy_price: 105, efficiency: 40, unit: "L" },
  Diesel: { energy_price: 92, efficiency: 19, unit: "L" },
  CNG: { energy_price: 82, efficiency: 25, unit: "kg" },
  EV: { energy_price: 9, efficiency: 8, unit: "kWh" },
};

const operatingDefaults = {
  fuel_type: "Petrol", energy_price: 105, efficiency: 40, maintenance_per_km: 1.2,
  pickup_km: 0, pickup_minutes: 0, waiting_minutes: 0, tolls: 0,
  deduction_percent: 0, target_hourly: 180,
};

export function fromProfile(user) {
  const selected = user?.fuel_type?.trim().toLowerCase();
  const fuel_type = selected === "electric" ? "EV" : Object.keys(FUEL_DEFAULTS).find((fuel) => fuel.toLowerCase() === selected);
  const preset = FUEL_DEFAULTS[fuel_type ?? "Petrol"];
  return { ...operatingDefaults, fuel_type: fuel_type ?? "Petrol", energy_price: preset.energy_price,
    efficiency: user?.mileage >= 0.01 && fuel_type ? user.mileage : preset.efficiency };
}
