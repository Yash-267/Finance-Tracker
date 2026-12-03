import { createContext, useContext, useEffect, useState, useCallback } from "react";
import api from "../api";
import { useAuth } from "./AuthContext";

const NotificationContext = createContext(null);
const POLL_INTERVAL_MS = 30000;

export function NotificationProvider({ children }) {
  const { user } = useAuth();
  const [alerts, setAlerts] = useState([]);

  const refresh = useCallback(() => {
    if (!user) return;
    api.get("/budgets/alerts").then((res) => setAlerts(res.data)).catch(() => {});
  }, [user]);

  useEffect(() => {
    if (!user) {
      setAlerts([]);
      return;
    }
    refresh();
    const interval = setInterval(refresh, POLL_INTERVAL_MS);
    return () => clearInterval(interval);
  }, [user, refresh]);

  async function markAsRead(id) {
    await api.patch(`/budgets/alerts/${id}/read`);
    refresh();
  }

  const unreadCount = alerts.filter((a) => !a.read).length;

  return (
    <NotificationContext.Provider value={{ alerts, unreadCount, refresh, markAsRead }}>
      {children}
    </NotificationContext.Provider>
  );
}

export function useNotifications() {
  return useContext(NotificationContext);
}
