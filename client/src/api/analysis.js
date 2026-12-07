import client from "./client";

export const lookupRoute = (pickup, dropoff) =>
  client.post("/api/route-info", { pickup, dropoff }, { timeout: 65000 });

export const analyzeRide = (details) => client.post("/api/rides/analyze", details);

export const getRideAnalysis = (id, signal) =>
  client.get(`/api/rides/${encodeURIComponent(id)}`, { signal });

export const sendChat = (messages) => client.post("/api/chat", { messages }, { timeout: 20000 });
