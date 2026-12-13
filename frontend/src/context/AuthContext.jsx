import { createContext, useContext, useEffect, useState } from "react";
import client from "../api/client";
import { DEMO_MODE_KEY, DEMO_USER, isDemoMode, isForcedDemoMode } from "../api/demoMode";

const AuthContext = createContext(null);

async function getFirebaseAuth() {
  const [{ auth }, firebaseAuth] = await Promise.all([
    import("../firebase"),
    import("firebase/auth"),
  ]);
  return { auth, firebaseAuth };
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => isDemoMode() ? DEMO_USER : null);
  const [loading, setLoading] = useState(() => !isDemoMode());

  const loadUser = async () => {
    if (isDemoMode()) {
      setUser(DEMO_USER);
      setLoading(false);
      return;
    }
    const { auth, firebaseAuth } = await getFirebaseAuth();
    const currentUser = auth.currentUser;
    if (!currentUser) {
      setLoading(false);
      return;
    }
    try {
      const token = await currentUser.getIdToken();
      client.defaults.headers.common.Authorization = `Bearer ${token}`;
      const { data } = await client.get("/auth/me");
      setUser(data);
    } catch {
      await firebaseAuth.signOut(auth);
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isDemoMode()) {
      loadUser();
      return undefined;
    }
    let unsubscribe = () => {};
    getFirebaseAuth().then(({ auth, firebaseAuth }) => {
      unsubscribe = firebaseAuth.onAuthStateChanged(auth, loadUser);
    });
    return () => unsubscribe();
  }, []);

  const login = async (email, password) => {
    const { auth, firebaseAuth } = await getFirebaseAuth();
    await firebaseAuth.signInWithEmailAndPassword(auth, email, password);
    await loadUser();
  };

  const register = async (username, email, password) => {
    const { auth, firebaseAuth } = await getFirebaseAuth();
    const credential = await firebaseAuth.createUserWithEmailAndPassword(auth, email, password);
    const token = await credential.user.getIdToken();
    await client.post(
      "/auth/firebase-profile",
      { username },
      { headers: { Authorization: `Bearer ${token}` } },
    );
    await loadUser();
  };

  const logout = async () => {
    if (!isDemoMode()) {
      const { auth, firebaseAuth } = await getFirebaseAuth();
      await firebaseAuth.signOut(auth);
    }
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
