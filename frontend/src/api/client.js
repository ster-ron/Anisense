import axios from "axios";
import demoAdapter from "./demoAdapter";
import { isDemoMode } from "./demoMode";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const client = axios.create({
  baseURL: API_URL,
  timeout: 15000,
});

client.interceptors.request.use((config) => {
  if (isDemoMode()) {
    config.adapter = demoAdapter;
    return config;
  }
  const token = localStorage.getItem("anisense_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export default client;
