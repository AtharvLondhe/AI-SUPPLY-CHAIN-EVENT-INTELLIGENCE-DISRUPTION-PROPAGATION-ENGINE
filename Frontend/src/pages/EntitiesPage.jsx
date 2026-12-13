import { useEffect, useState } from "react";
import { api } from "../api";

export default function EntitiesPage() {
  const [entities, setEntities] = useState([]);
  const [entityType, setEntityType] = useState("");
  const [search, setSearch] = useState("");
  const [queryName, setQueryName] = useState("Vertex Electronics");
  const [queryCity, setQueryCity] = useState("Austin");
  const [resolution, setResolution] = useState(null);
  const [error, setError] = useState("");
  const [syncMessage, setSyncMessage] = useState("");

  async function loadEntities(typeFilter = entityType, q = search) {
    setError("");
    try {
      const data = await api.listEntities({ entity_type: typeFilter, q, limit: 25 });
      setEntities(data.items || []);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    loadEntities();
  }, []);

  async function handleSync() {
    setError("");
    try {
      const res = await api.syncEntities();
      setSyncMessage(`Synced ${res.synced} canonical entities (${res.created} new).`);
      await loadEntities();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleResolve(e) {
    e.preventDefault();
    setError("");
    try {
      const res = await api.resolveEntity({ name: queryName, city: queryCity || null });
      setResolution(res);
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Entity Resolution &amp; Canonical Directory</h2>
          <p>Match external supplier or facility mentions to canonical supply-chain IDs with evidence.</p>
        </div>
        <button className="primary" onClick={handleSync}>
          Sync Canonical Entities
        </button>
      </div>

      {error && <div className="error-box">{error}</div>}
      {syncMessage && <div className="card" style={{ marginBottom: "16px" }}>{syncMessage}</div>}

      <div className="two-col">
        <section className="card">
          <h3>Resolve Entity Name</h3>
          <form onSubmit={handleResolve} style={{ display: "grid", gap: "10px" }}>
            <input
              type="text"
              placeholder="Organization, facility, or SKU name"
              value={queryName}
              onChange={(e) => setQueryName(e.target.value)}
            />
            <input
              type="text"
              placeholder="Optional city (e.g., Austin, Taipei)"
              value={queryCity}
              onChange={(e) => setQueryCity(e.target.value)}
            />
            <button type="submit" className="primary">
              Resolve to Canonical Entity
            </button>
          </form>

          {resolution && (
            <div style={{ marginTop: "14px", fontSize: "13px" }}>
              <div>
                <strong>Status:</strong>{" "}
                {resolution.resolved
                  ? `Resolved to ${resolution.match.canonical_id} (${resolution.match.confidence_level} confidence)`
                  : "No confident match found"}
              </div>
              {resolution.candidates?.length > 0 && (
                <table style={{ marginTop: "10px" }}>
                  <thead>
                    <tr>
                      <th>Canonical ID</th>
                      <th>Name</th>
                      <th>Method</th>
                      <th>Score</th>
                    </tr>
                  </thead>
                  <tbody>
                    {resolution.candidates.map((cand) => (
                      <tr key={cand.canonical_id}>
                        <td>{cand.canonical_id}</td>
                        <td>
                          {cand.canonical_name}
                          <div className="muted">{cand.evidence.join("; ")}</div>
                        </td>
                        <td>{cand.match_method}</td>
                        <td>{cand.confidence}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          )}
        </section>

        <section className="card">
          <h3>Canonical Entities</h3>
          <div className="toolbar">
            <input
              type="text"
              placeholder="Search name or ID..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            <select value={entityType} onChange={(e) => setEntityType(e.target.value)}>
              <option value="">All Types</option>
              <option value="supplier">Supplier</option>
              <option value="facility">Facility</option>
              <option value="product">Product</option>
              <option value="component">Component</option>
            </select>
            <button onClick={() => loadEntities(entityType, search)}>Search</button>
          </div>
          <table>
            <thead>
              <tr>
                <th>Canonical ID</th>
                <th>Type</th>
                <th>Canonical Name</th>
                <th>Location</th>
              </tr>
            </thead>
            <tbody>
              {entities.map((ent) => (
                <tr key={ent.canonical_id}>
                  <td><strong>{ent.canonical_id}</strong></td>
                  <td>{ent.entity_type}</td>
                  <td>{ent.canonical_name}</td>
                  <td>{ent.city ? `${ent.city}, ${ent.country}` : "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      </div>
    </div>
  );
}
