const currency = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" });

export const money = (value) => value == null ? "—" : currency.format(value);
export const percent = (value) => value == null ? "—" : `${Number(value).toFixed(1)}%`;

export function localDate() {
  const now = new Date();
  return [now.getFullYear(), String(now.getMonth() + 1).padStart(2, "0"), String(now.getDate()).padStart(2, "0")].join("-");
}
