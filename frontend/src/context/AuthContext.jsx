import { createContext, useContext, useEffect, useRef, useState } from "react";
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
  const signingIn = useRef(false);

  const loadUser = async () => {
    if (isDemoMode()) {
      setUser(DEMO_USER);
      setLoading(false);
      return;
    }
    try {
      const { auth, firebaseAuth } = await getFirebaseAuth();
      if (!auth.currentUser) return;
      try {
        const { data } = await client.get("/auth/me");
        setUser(data);
      } catch (err) {
        // Only a rejected account ends the session; a slow or offline API does not.
        if (err?.response?.status === 401) await firebaseAuth.signOut(auth);
        setUser(null);
        throw err;
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isDemoMode()) {
      loadUser();
      return undefined;
    }
    let active = true;
    let unsubscribe = () => {};
    getFirebaseAuth()
      .then(({ auth, firebaseAuth }) => {
        if (!active) return;
        unsubscribe = firebaseAuth.onAuthStateChanged(auth, () => {
          // login() and register() load the user themselves.
          if (!signingIn.current) loadUser().catch(() => {});
        });
      })
      .catch(() => setLoading(false));
    return () => {
      active = false;
      unsubscribe();
    };
  }, []);

  // Signing in for real ends a demo, or the demo data would replace the account's.
  const leaveDemo = () => {
    if (!isDemoMode()) return;
    localStorage.removeItem(DEMO_MODE_KEY);
    setUser(null);
  };

  const login = async (email, password) => {
    leaveDemo();
    const { auth, firebaseAuth } = await getFirebaseAuth();
    signingIn.current = true;
    try {
      await firebaseAuth.signInWithEmailAndPassword(auth, email, password);
      await loadUser();
    } finally {
      signingIn.current = false;
    }
  };

  const register = async (username, email, password) => {
    leaveDemo();
    const { auth, firebaseAuth } = await getFirebaseAuth();
    signingIn.current = true;
    try {
      const credential = await firebaseAuth.createUserWithEmailAndPassword(auth, email, password);
      try {
        await client.post("/auth/firebase-profile", { username });
      } catch (err) {
        // Without a profile the account is unusable, so free the email for another try.
        // A 403 means an older account owns it, which the user can link once verified.
        if (err?.response?.status !== 403) await credential.user.delete().catch(() => {});
        await firebaseAuth.signOut(auth).catch(() => {});
        throw err;
      }
      await loadUser();
    } finally {
      signingIn.current = false;
    }
  };

  const resetPassword = async (email) => {
    const { auth, firebaseAuth } = await getFirebaseAuth();
    try {
      await firebaseAuth.sendPasswordResetEmail(auth, email);
    } catch (err) {
      // Stay silent about unknown emails, so this can't reveal who has an account.
      if (err?.code !== "auth/user-not-found") throw err;
    }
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
    localStorage.removeItem("anisense_token");
    localStorage.setItem(DEMO_MODE_KEY, "true");
    setUser(DEMO_USER);
    setLoading(false);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, resetPassword, logout, startDemo }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
