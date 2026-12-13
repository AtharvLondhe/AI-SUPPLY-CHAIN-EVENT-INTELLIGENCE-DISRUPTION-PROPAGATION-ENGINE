import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";

export default function OverviewPage() {
  const [summary, setSummary] = useState(null);
  const [recentEvents, setRecentEvents] = useState([]);
  const [rawText, setRawText] = useState(
    "Operations at an electronics facility in Taipei were suspended for 5 days after a severe power outage."
  );
  const [extracted, setExtracted] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([api.summary(), api.listEvents({ limit: 5 })])
      .then(([sumData, evtData]) => {
        setSummary(sumData);
        setRecentEvents(evtData.items || []);
      })
      .catch((err) => setError(err.message));
  }, []);

  async function handleExtract(e) {
    e.preventDefault();
    setError("");
    try {
      const res = await api.extractEvent(rawText);
      setExtracted(res);
    } catch (err) {
      setError(err.message);
    }
  }

  const counts = summary?.counts || {};
  const highlights = summary?.risk_highlights || {};

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Global Supply-Chain Overview</h2>
          <p>Live visibility across suppliers, facilities, products, and external disruption events.</p>
        </div>
        <Link to="/graph">
          <button className="primary">Explore Dependency Graph</button>
        </Link>
      </div>

      {error && <div className="error-box">{error}</div>}

      <div className="kpi-grid">
        <div className="card">
          <div className="kpi-label">Suppliers</div>
          <div className="kpi-value">{counts.suppliers ?? "-"}</div>
        </div>
        <div className="card">
          <div className="kpi-label">Facilities</div>
          <div className="kpi-value">{counts.facilities ?? "-"}</div>
        </div>
        <div className="card">
          <div className="kpi-label">Products (SKUs)</div>
          <div className="kpi-value">{counts.products ?? "-"}</div>
        </div>
        <div className="card">
          <div className="kpi-label">Active Events</div>
          <div className="kpi-value">{highlights.active_events ?? "-"}</div>
        </div>
        <div className="card">
          <div className="kpi-label">High-Risk Suppliers</div>
          <div className="kpi-value">{highlights.high_risk_suppliers ?? "-"}</div>
        </div>
        <div className="card">
          <div className="kpi-label">Canonical Entities</div>
          <div className="kpi-value">{counts.canonical_entities ?? "-"}</div>
        </div>
      </div>

      <div className="two-col">
        <section className="card">
          <h3>Recent Disruption Events</h3>
          {recentEvents.length === 0 ? (
            <p className="muted">No events ingested yet. Upload data or create an event from text.</p>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Type</th>
                  <th>Location</th>
                  <th>Severity</th>
                </tr>
              </thead>
              <tbody>
                {recentEvents.map((ev) => (
                  <tr key={ev.event_id}>
                    <td>
                      <Link to={`/graph?source=${ev.event_id}`}>{ev.event_id}</Link>
                    </td>
                    <td>{ev.event_type}</td>
                    <td>{ev.city || ev.location_facility_id || "Unknown"}</td>
                    <td>
                      <span className={`badge badge-${ev.severity || "Medium"}`}>
                        {ev.severity || "Medium"}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>

        <section className="card">
          <h3>Quick NLP Event Extractor</h3>
          <p className="muted">Test converting unstructured alert text into a structured event preview.</p>
          <form onSubmit={handleExtract}>
            <textarea
              rows={3}
              style={{ width: "100%", marginBottom: "10px" }}
              value={rawText}
              onChange={(e) => setRawText(e.target.value)}
            />
            <button type="submit" className="primary">
              Extract Event Fields
            </button>
          </form>
          {extracted && (
            <div style={{ marginTop: "12px", fontSize: "13px" }}>
              <div><strong>Event Type:</strong> {extracted.event_type || "Unclassified"}</div>
              <div><strong>City:</strong> {extracted.city || "Not matched"}</div>
              <div><strong>Facility:</strong> {extracted.location_facility_id || "None"}</div>
              <div><strong>Severity:</strong> {extracted.severity}</div>
              <div><strong>Est. Duration:</strong> {extracted.duration_estimate_days ?? "N/A"} days</div>
              <div><strong>Method:</strong> {extracted.method}</div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
