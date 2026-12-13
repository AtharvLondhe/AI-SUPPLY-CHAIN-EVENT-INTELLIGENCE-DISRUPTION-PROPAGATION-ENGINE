import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";

export default function EventsPage() {
  const [events, setEvents] = useState([]);
  const [total, setTotal] = useState(0);
  const [filters, setFilters] = useState({ q: "", severity: "", status: "" });
  const [selected, setSelected] = useState(null);
  const [newText, setNewText] = useState("");
  const [source, setSource] = useState("Operations Feed");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  async function loadEvents(activeFilters = filters) {
    setError("");
    try {
      const data = await api.listEvents({ ...activeFilters, limit: 25 });
      setEvents(data.items || []);
      setTotal(data.total || 0);
      if (data.items?.length && !selected) {
        setSelected(data.items[0]);
      }
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    loadEvents();
  }, []);

  async function handleCreateFromText(e) {
    e.preventDefault();
    if (!newText.trim()) return;
    setSaving(true);
    setError("");
    try {
      const created = await api.createEventFromText({ text: newText, source, source_credibility: "Medium" });
      setNewText("");
      setSelected(created);
      await loadEvents();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Event Intelligence</h2>
          <p>Filter structured disruption events or ingest new unstructured reports via NLP.</p>
        </div>
        <span className="muted">{total} total event(s)</span>
      </div>

      {error && <div className="error-box">{error}</div>}

      <section className="card" style={{ marginBottom: "16px" }}>
        <h3>Ingest Event from Unstructured Text</h3>
        <form onSubmit={handleCreateFromText} className="toolbar" style={{ marginBottom: 0 }}>
          <input
            type="text"
            style={{ flex: 2, minWidth: "240px" }}
            placeholder="e.g., Port closure in Chennai delayed semiconductor shipments for 6 days"
            value={newText}
            onChange={(e) => setNewText(e.target.value)}
          />
          <input
            type="text"
            style={{ width: "180px" }}
            placeholder="Source"
            value={source}
            onChange={(e) => setSource(e.target.value)}
          />
          <button type="submit" className="primary" disabled={saving}>
            {saving ? "Extracting..." : "Extract & Save"}
          </button>
        </form>
      </section>

      <div className="toolbar">
        <input
          type="text"
          placeholder="Search event text..."
          value={filters.q}
          onChange={(e) => setFilters({ ...filters, q: e.target.value })}
        />
        <select
          value={filters.severity}
          onChange={(e) => setFilters({ ...filters, severity: e.target.value })}
        >
          <option value="">All Severities</option>
          <option value="Critical">Critical</option>
          <option value="High">High</option>
          <option value="Medium">Medium</option>
          <option value="Low">Low</option>
        </select>
        <select
          value={filters.status}
          onChange={(e) => setFilters({ ...filters, status: e.target.value })}
        >
          <option value="">All Statuses</option>
          <option value="Detected">Detected</option>
          <option value="Validated">Validated</option>
          <option value="Monitoring">Monitoring</option>
          <option value="Closed">Closed</option>
        </select>
        <button className="primary" onClick={() => loadEvents(filters)}>
          Apply Filters
        </button>
      </div>

      <div className="two-col">
        <section className="card">
          <table>
            <thead>
              <tr>
                <th>Event ID</th>
                <th>Type</th>
                <th>City</th>
                <th>Severity</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {events.map((ev) => (
                <tr key={ev.event_id} onClick={() => setSelected(ev)} style={{ cursor: "pointer" }}>
                  <td><strong>{ev.event_id}</strong></td>
                  <td>{ev.event_type}</td>
                  <td>{ev.city || "-"}</td>
                  <td>
                    <span className={`badge badge-${ev.severity || "Medium"}`}>
                      {ev.severity || "Medium"}
                    </span>
                  </td>
                  <td>{ev.event_status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>

        <section className="card">
          <h3>Event Detail</h3>
          {!selected ? (
            <p className="muted">Select an event row to inspect its details and graph exposure.</p>
          ) : (
            <div style={{ display: "grid", gap: "8px", fontSize: "14px" }}>
              <div><strong>ID:</strong> {selected.event_id}</div>
              <div><strong>Type:</strong> {selected.event_type}</div>
              <div><strong>Severity / Status:</strong> {selected.severity} / {selected.event_status}</div>
              <div>
                <strong>Location:</strong> {selected.city || "Unknown"}, {selected.country || "-"} (
                {selected.location_facility_id || "No facility linked"})
              </div>
              <div><strong>Source:</strong> {selected.source || "-"} ({selected.source_credibility || "-"})</div>
              <div><strong>Estimated Duration:</strong> {selected.duration_estimate_days ?? "-"} days</div>
              <div><strong>Raw Text:</strong></div>
              <div style={{ background: "#f8fafc", padding: "10px", borderRadius: "6px" }}>
                {selected.raw_event_text || "No raw event text recorded."}
              </div>
              <div style={{ marginTop: "6px" }}>
                <Link to={`/graph?source=${selected.event_id}`}>
                  <button className="primary">Trace Downstream Exposure</button>
                </Link>
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
