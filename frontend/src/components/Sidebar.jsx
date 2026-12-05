import { useState } from "react";
import { NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useNotifications } from "../context/NotificationContext";

export default function Sidebar() {
  const { logout, user } = useAuth();
  const { unreadCount } = useNotifications();
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        Ledger
        <NavLink
          className="sidebar-alerts"
          to="/alerts"
          aria-label={unreadCount > 0 ? `Alerts (${unreadCount} unread)` : "Alerts"}
          title="Alerts"
          onClick={() => setMenuOpen(false)}
        >
          <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round">
            <path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4" />
          </svg>
          {unreadCount > 0 && <span className="nav-badge" aria-hidden="true">{unreadCount}</span>}
        </NavLink>
      </div>
      <button className="sidebar-menu-toggle" type="button" aria-expanded={menuOpen} aria-controls="sidebar-navigation" onClick={() => setMenuOpen(!menuOpen)}>
        {menuOpen ? "Close menu" : "Menu"}
      </button>
      <nav id="sidebar-navigation" className="sidebar-nav" data-open={menuOpen} onClick={(event) => {
        if (event.target.closest("a")) setMenuOpen(false);
      }}>
        <NavLink to="/" end>Dashboard</NavLink>
        <NavLink to="/transactions">Transactions</NavLink>
        <NavLink to="/recurring">Recurring</NavLink>
        <NavLink to="/groups">Groups</NavLink>
        <NavLink to="/budgets">Budgets</NavLink>
        <NavLink to="/analytics">Analytics</NavLink>
        {user?.role === "admin" && <NavLink to="/admin">Admin</NavLink>}
      </nav>
      <button className="sidebar-logout" onClick={logout}>Log out</button>
    </aside>
  );
}
