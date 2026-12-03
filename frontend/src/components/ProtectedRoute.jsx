import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function ProtectedRoute({ children }) {
  const { isLoaded, isSignedIn, user, error, logout } = useAuth();
  if (!isLoaded) return <p role="status">Loading sign-in…</p>;
  if (!isSignedIn) return <Navigate to="/login" replace />;
  if (error) {
    return (
      <main className="page">
        <p role="alert">{error}</p>
        <button type="button" onClick={() => window.location.reload()}>Try again</button>
        <button type="button" onClick={logout}>Sign out</button>
      </main>
    );
  }
  if (!user) return <p role="status">Loading your Ledger account…</p>;
  return children;
}
