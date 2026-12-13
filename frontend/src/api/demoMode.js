export const DEMO_MODE_KEY = "anisense_demo_mode";

export const DEMO_USER = {
  id: 0,
  username: "Demo viewer",
  email: "demo@anisense.local",
  role: "user",
};

export function isDemoMode() {
  return import.meta.env.VITE_DEMO_MODE === "true"
    || (import.meta.env.DEV && localStorage.getItem(DEMO_MODE_KEY) === "true");
}

export function isForcedDemoMode() {
  return import.meta.env.VITE_DEMO_MODE === "true";
}
