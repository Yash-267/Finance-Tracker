import { useEffect, useState } from "react";
import { useAuth as useClerkAuth, useReverification } from "@clerk/react";
import { isReverificationCancelledError } from "@clerk/react/errors";
import api from "../api";
import { useAuth } from "../context/AuthContext";

const monthNames = ["January","February","March","April","May","June","July","August","September","October","November","December"];

export default function Dashboard() {
  const { logout, user: profile } = useAuth();
  const { getToken } = useClerkAuth();
  const now = new Date();
  const [year, setYear] = useState(now.getFullYear());
  const [month, setMonth] = useState(now.getMonth() + 1);
  const [monthlyResult, setMonthlyResult] = useState(null);
  const selectedResult = monthlyResult?.year === year && monthlyResult.month === month ? monthlyResult : null;
  const summary = selectedResult?.summary;
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState("");

  const deleteAccount = useReverification(async () => {
    const token = await getToken({ skipCache: true });
    try {
      await api.delete("/auth/me", { headers: { Authorization: `Bearer ${token}` } });
    } catch (error) {
      const data = error.response?.data;
      if (data?.clerk_error?.reason === "reverification-error") return data;
      throw error;
    }
  });

  async function handleDeleteAccount(event) {
    event.preventDefault();
    setDeleteError("");
    setDeleting(true);
    try {
      await deleteAccount();
      await logout();
    } catch (error) {
      if (!isReverificationCancelledError(error)) {
        const detail = error.response?.data?.detail;
        setDeleteError(typeof detail === "string" ? detail : "Couldn't delete your account. Please try again.");
      }
    } finally {
      setDeleting(false);
    }
  }

  useEffect(() => {
    const controller = new AbortController();
    api.get("/transactions/analytics/monthly", {
      params: { year, month },
      signal: controller.signal,
    }).then(({ data }) => {
      if (!controller.signal.aborted) setMonthlyResult({ year, month, summary: data });
    }).catch(() => {
      if (!controller.signal.aborted) setMonthlyResult({ year, month, error: "Couldn't load this month's totals." });
    });
    return () => controller.abort();
  }, [year, month]);

  return (
    <div className="page monthly-dashboard">
      <div className="page-header">
        <div>
          <h1>Monthly-Dashboard</h1>

          {profile && (
            <div className="user-info">
              <span>{profile.username}</span>
              <span>{profile.email}</span>
            </div>
          )}
        </div>

        <div className="month-picker">
          <select aria-label="Month" value={month} onChange={(e) => setMonth(Number(e.target.value))}>
            {monthNames.map((name, i) => (
              <option key={i} value={i + 1}>{name}</option>
            ))}
          </select>

          <input
            aria-label="Year"
            type="number"
            value={year}
            onChange={(e) => setYear(Number(e.target.value))}
          />
        </div>
      </div>

      {selectedResult?.error && <p className="form-error" role="alert">{selectedResult.error}</p>}
      {summary && (
        <div className="stat-row">
          <div className="stat-block stat-income">
            <span className="stat-label">Income</span>
            <span className="stat-value">₹{summary.total_income.toFixed(2)}</span>
          </div>

          <div className="stat-block stat-expense">
            <span className="stat-label">Expense</span>
            <span className="stat-value">₹{summary.total_expense.toFixed(2)}</span>
          </div>

          <div className="stat-block stat-balance">
            <span className="stat-label">Monthly Balance</span>
            <span className="stat-value">₹{summary.monthly_balance.toFixed(2)}</span>
            <details className="cumulative-balance">
              <summary>Cumulative Balance</summary>
              <div className="stat-value">₹{summary.cumulative_balance.toFixed(2)}</div>
              <div className="stat-label">Carried over from earlier months · ₹{summary.carryover_balance.toFixed(2)}</div>
            </details>
          </div>
        </div>
      )}

      <details className="account-deletion" onToggle={(event) => {
        if (!event.currentTarget.open) {
          setDeleteError("");
        }
      }}>
        <summary>Delete account</summary>
        <p>Permanently delete your account, transactions, budgets, and group activity. Groups you own pass to another member if one remains.</p>
        <form className="inline-form" onSubmit={handleDeleteAccount}>
          <button type="submit" disabled={deleting}>{deleting ? "Deleting account…" : "Permanently delete account"}</button>
        </form>
        {deleteError && <p className="form-error" role="alert">{deleteError}</p>}
      </details>
    </div>
  );
}
