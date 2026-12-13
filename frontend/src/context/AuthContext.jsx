import { createContext, useContext, useEffect, useState } from "react";
import client from "../api/client";
import { DEMO_MODE_KEY, DEMO_USER, isDemoMode, isForcedDemoMode } from "../api/demoMode";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => isDemoMode() ? DEMO_USER : null);
  const [loading, setLoading] = useState(() => !isDemoMode());

  const loadUser = async () => {
    if (isDemoMode()) {
      setUser(DEMO_USER);
      setLoading(false);
      return;
    }
    const token = localStorage.getItem("anisense_token");
    if (!token) {
      setLoading(false);
      return;
    }
    try {
      const { data } = await client.get("/auth/me");
      setUser(data);
    } catch {
      localStorage.removeItem("anisense_token");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadUser();
  }, []);

  const login = async (username, password) => {
    const { data } = await client.post("/auth/login", { username, password });
    localStorage.setItem("anisense_token", data.access_token);
    await loadUser();
  };

  const register = async (username, email, password) => {
    await client.post("/auth/register", { username, email, password });
    await login(username, password);
  };

  const logout = () => {
    localStorage.removeItem("anisense_token");
    localStorage.removeItem(DEMO_MODE_KEY);
    if (isForcedDemoMode()) {
      setUser(DEMO_USER);
      setLoading(false);
      return;
    }
    setUser(null);
  };

  const startDemo = () => {
    if (!import.meta.env.DEV && !isForcedDemoMode()) return;
    localStorage.removeItem("anisense_token");
    localStorage.setItem(DEMO_MODE_KEY, "true");
    setUser(DEMO_USER);
    setLoading(false);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, startDemo }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
