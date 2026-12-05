import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../api";

export default function Groups() {
  const [groups, setGroups] = useState([]);
  const [name, setName] = useState("");
  const [error, setError] = useState("");

  function loadGroups() {
    api.get("/groups/").then((res) => setGroups(res.data));
  }

  useEffect(() => {
    loadGroups();
  }, []);

  async function handleCreate(e) {
    e.preventDefault();
    setError("");
    try {
      await api.post("/groups/create", { name });
      setName("");
      loadGroups();
    } catch {
      setError("Couldn't create group.");
    }
  }

  return (
    <div className="page">
      <h1>Group Bill Splitting</h1>
      <p className="page-subtitle">
        Split expenses with friends, roommates, group trips, and more.
      </p>

      <form className="inline-form" onSubmit={handleCreate}>
        <input
          placeholder="Group name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          required
        />
        <button type="submit">Create group</button>
      </form>
      {error && <p className="form-error">{error}</p>}

      {groups.length === 0 ? (
        <p className="empty-note">No groups yet — create one above.</p>
      ) : (
        <div className="group-list">
          {groups.map((g) => (
            <Link className="group-card" to={`/groups/${g.id}`} key={g.id}>
              <span className="group-card-name">{g.name}</span>
              <span className="group-card-arrow">›</span>
            </Link>
          ))}
        </div>
      )}

      <div className="features-section">
        <div className="feature-card">
          <h3>Easy Addition</h3>
          <p>Use email to add members to your group</p>
        </div>
        <div className="feature-card">
          <h3>Track Balances</h3>
          <p>Keep track of shared expenses and see who owes whom at a glance.</p>
        </div>

        <div className="feature-card">
          <h3>Flexible Splitting</h3>
          <p>Add expenses to your groups anytime and split them however you want.</p>
        </div>

        <div className="feature-card">
          <h3>Settle Up</h3>
          <p>Settle up with friends and roommates easily with minimal payments.</p>
        </div>
      </div>
    </div>
  );
}