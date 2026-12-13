import axios from "axios";
import demoAdapter from "./demoAdapter";
import { isDemoMode } from "./demoMode";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const client = axios.create({
  baseURL: API_URL,
  timeout: 15000,
});

client.interceptors.request.use(async (config) => {
  if (isDemoMode()) {
    config.adapter = demoAdapter;
    return config;
  }
  const { auth } = await import("../firebase");
  const currentUser = auth.currentUser;
  if (currentUser) {
    const token = await currentUser.getIdToken();
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default client;
