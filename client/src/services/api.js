// Central Axios instance + API helper functions for talking to the FastAPI backend.
import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
});

// ---- Visitor endpoints ----

export const registerVisitor = (formData) =>
  api.post("/register", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });

export const recordEntry = (formData) =>
  api.post("/entry", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });

export const recordExit = (formData) =>
  api.post("/exit", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });

export const getVisitors = (search = "") =>
  api.get("/visitors", { params: { search } });

export const getVisitLogs = () => api.get("/visitlogs");

export const deleteVisitor = (visitorId) =>
  api.delete(`/visitor/${visitorId}`);

export const adminLogin = (idToken) => api.post("/login", { id_token: idToken });

export default api;
