import client from "./client";

export const login = (email, password) =>
  client.post("/api/auth/login", { email, password }, { publicRequest: true });

export const me = () => client.get("/api/auth/me");

export const register = (formData) =>
  client.post("/api/auth/register", formData, { publicRequest: true });

export const startOnboarding = () =>
  client.post("/api/auth/onboarding", null, { publicRequest: true });
