import { startOnboarding } from "./auth";
import client from "./client";

const toFormData = (file) => {
  const formData = new FormData();
  formData.append("file", file);
  return formData;
};

export const extractRideOcr = (file) =>
  client.post("/ocr/ride", toFormData(file), { timeout: 30000 });

export async function extractVehicleOcr(file) {
  const { data } = await startOnboarding();
  return client.post("/ocr/vehicle", toFormData(file), {
    publicRequest: true,
    timeout: 30000,
    headers: { Authorization: `Bearer ${data.access_token}` },
  });
}
