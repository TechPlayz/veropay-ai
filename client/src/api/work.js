import client from "./client";

export const getDashboardData = (params) => client.get("/api/dashboard", { params });
export const saveCompletedJob = (id, data) => client.post(`/jobs/from-analysis/${id}`, data);
export const updatePayout = (id, actual_payout) => client.patch(`/jobs/${id}/payout`, { actual_payout });
export const compareScenarios = (baseline, modified) =>
  client.post("/api/fairness/simulate", { baseline, modified });
export const getAnomalies = () => client.get("/api/intelligence/anomalies");
export const predictEarnings = (data) => client.post("/api/intelligence/prediction", data);
export const updateVehicle = (data) => client.patch("/api/auth/vehicle", data);

export const planShift = (data) => client.post("/api/intelligence/shift", data);
export const getAlgorithmLab = () => client.get("/api/intelligence/lab");
export const evaluateRideDecision = (id, weights, signal) =>
  client.post(`/api/rides/${encodeURIComponent(id)}/decision`, weights, { signal });
