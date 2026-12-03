import { createContext, useContext, useEffect, useState } from "react";
import { useAuth as useClerkAuth } from "@clerk/react";
import api from "../api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const { isLoaded, isSignedIn, sessionId, getToken, signOut } = useClerkAuth();
  const [profile, setProfile] = useState(null);

  useEffect(() => {
    if (!sessionId) return;

    const controller = new AbortController();
    const interceptor = api.interceptors.request.use(async (config) => {
      const token = await getToken();
      if (token) config.headers.set("Authorization", `Bearer ${token}`, false);
      return config;
    });
    api.get("/auth/me", { signal: controller.signal })
      .then(({ data }) => {
        if (!controller.signal.aborted) setProfile({ sessionId, user: data });
      })
      .catch((error) => {
        if (controller.signal.aborted) return;
        const detail = error.response?.data?.detail;
        setProfile({
          sessionId,
          error: typeof detail === "string" ? detail : "Could not load your Ledger account.",
        });
      });

    return () => {
      controller.abort();
      api.interceptors.request.eject(interceptor);
    };
  }, [sessionId, getToken]);

  const current = profile?.sessionId === sessionId ? profile : null;
  return (
    <AuthContext.Provider value={{
      isLoaded,
      isSignedIn,
      user: current?.user,
      error: current?.error,
      logout: () => signOut({ redirectUrl: "/login" }),
    }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
