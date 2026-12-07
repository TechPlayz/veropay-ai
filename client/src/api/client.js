import axios from "axios";

const client = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/",
  timeout: 15000,
});

client.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token && !config.publicRequest) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

client.interceptors.response.use(undefined, (error) => {
  const token = localStorage.getItem("token");
  if (error.response?.status === 401 && token && !error.config?.publicRequest &&
      error.config?.headers?.get("Authorization") === `Bearer ${token}`) {
    localStorage.removeItem("token");
    window.location.assign("/login?session=expired");
  }
  return Promise.reject(error);
});

export function apiErrorMessage(error, fallback = "The request could not be completed.") {
  const detail = error.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    const fields = [...new Set(detail.map((entry) => entry.loc?.[1]).filter(
      (name) => typeof name === "string" && /^[a-z_]+$/.test(name)
    ))];
    return fields.length ? `Check these fields: ${fields.join(", ")}.` : "Check the information you entered.";
  }
  if (error.code === "ECONNABORTED") return "The request timed out. Try again.";
  if (error.code === "ERR_NETWORK") return "Could not reach VeroPay. Check your connection.";
  return fallback;
}

export default client;
