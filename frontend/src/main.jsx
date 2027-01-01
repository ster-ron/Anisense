import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import "./index.css";
import { AuthProvider, useAuth } from "./context/AuthContext";

import Layout from "./components/Layout";
import Login from "./pages/Login";
import Register from "./pages/Register";
import ForgotPassword from "./pages/ForgotPassword";
import Dashboard from "./pages/Dashboard";
import Discover from "./pages/Discover";
import AnimeDetail from "./pages/AnimeDetail";
import Library from "./pages/Library";
import Journal from "./pages/Journal";
import ElsieChat from "./pages/ElsieChat";
import Onboarding from "./pages/Onboarding";
import { isForcedDemoMode } from "./api/demoMode";

function Protected({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="p-10 text-muted">Loading…</div>;
  if (!user) return <Navigate to="/login" replace />;
  return children;
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route
          path="/login"
          element={isForcedDemoMode() ? <Navigate to="/" replace /> : <Login />}
        />
        <Route
          path="/register"
          element={isForcedDemoMode() ? <Navigate to="/" replace /> : <Register />}
        />
        <Route
          path="/forgot-password"
          element={isForcedDemoMode() ? <Navigate to="/" replace /> : <ForgotPassword />}
        />
        <Route
          path="/"
          element={
            <Protected>
              <Layout />
            </Protected>
          }
        >
          <Route index element={<Dashboard />} />
          <Route path="discover" element={<Discover />} />
          <Route path="anime/:id" element={<AnimeDetail />} />
          <Route path="library" element={<Library />} />
          <Route path="journal" element={<Journal />} />
          <Route path="elsie" element={<ElsieChat />} />
          <Route path="onboarding" element={<Onboarding />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <AuthProvider>
      <App />
    </AuthProvider>
  </React.StrictMode>
);
