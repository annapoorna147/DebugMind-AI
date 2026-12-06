import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8001",
  timeout: 60000,
  headers: {
    "Content-Type": "application/json",
  },
});

export const checkBackend = async () => {
  const response = await api.get("/api/health");
  return response.data;
};

export const debugCode = async (code, traceback = null) => {
  const response = await api.post("/api/debug", {
    code,
    traceback,
  });
  return response.data;
};

export const fixCode = async (code) => {
  const response = await api.post("/api/fix", { code });
  return response.data;
};

export default api;
