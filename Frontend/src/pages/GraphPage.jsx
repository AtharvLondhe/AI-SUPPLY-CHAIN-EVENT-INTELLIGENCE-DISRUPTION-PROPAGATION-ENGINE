import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { api } from "../api";

export default function GraphPage() {
  const [searchParams] = useSearchParams();
  const [summary, setSummary] = useState(null);
  const [entityId, setEntityId] = useState(searchParams.get("source") || "FAC0001");
  const [targetId, setTargetId] = useState("SKU-00001");
  const [neighbors, setNeighbors] = useState(null);
  const [downstream, setDownstream] = useState(null);
  const [pathsResult, setPathsResult] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .graphSummary()
      .then(setSummary)
      .catch((err) => setError(err.message));
  }, []);

  async function inspectEntity(idToInspect = entityId) {
    setError("");
    try {
      const [nb, ds] = await Promise.all([
        api.graphNeighbors(idToInspect),
        api.graphDownstream(idToInspect, 3),
      ]);
      setNeighbors(nb);
      setDownstream(ds);
    } catch (err) {
      setError(err.message);
    }
  }

  async function findPaths(e) {
    e.preventDefault();
    setError("");
    try {
      const res = await api.graphPath(entityId, targetId, 6);
      setPathsResult(res);
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h2>Supply-Chain Graph &amp; Dependency Paths</h2>
          <p>Inspect multi-tier neighbors and trace exact dependency paths between entities.</p>
        </div>
      </div>

      {error && <div className="error-box">{error}</div>}

      {summary && (
        <div className="kpi-grid">
          <div className="card">
            <div className="kpi-label">Graph Nodes</div>
            <div className="kpi-value">{summary.total_nodes}</div>
          </div>
          <div className="card">
            <div className="kpi-label">Graph Edges</div>
            <div className="kpi-value">{summary.total_edges}</div>
          </div>
          <div className="card">
            <div className="kpi-label">Products</div>
            <div className="kpi-value">{summary.nodes_by_type?.product ?? 0}</div>
          </div>
          <div className="card">
            <div className="kpi-label">Orders</div>
            <div className="kpi-value">{summary.nodes_by_type?.order ?? 0}</div>
          </div>
        </div>
      )}

      <section className="card" style={{ marginBottom: "16px" }}>
        <h3>Dependency Path Finder</h3>
        <form onSubmit={findPaths} className="toolbar" style={{ marginBottom: "8px" }}>
          <input
            type="text"
            placeholder="Source ID (e.g., EVT00001, FAC0001, SUP0001)"
            value={entityId}
            onChange={(e) => setEntityId(e.target.value)}
          />
          <input
            type="text"
            placeholder="Target ID (e.g., SKU-00001, ORD00001)"
            value={targetId}
            onChange={(e) => setTargetId(e.target.value)}
          />
          <button type="submit" className="primary">
            Find Dependency Path
          </button>
          <button type="button" onClick={() => inspectEntity(entityId)}>
            Inspect Neighbors &amp; Downstream
          </button>
        </form>

        {pathsResult && (
          <div style={{ marginTop: "12px" }}>
            {!pathsResult.found ? (
              <p className="muted">
                No directed dependency path found from {entityId} to {targetId} within 6 hops.
              </p>
            ) : (
              pathsResult.paths.map((path, idx) => (
                <div key={idx}>
                  <div className="path-box">
                    {path.nodes.map((node, nodeIdx) => (
                      <span key={`${node.id}-${nodeIdx}`} style={{ display: "inline-flex", alignItems: "center", gap: "8px" }}>
                        <span className="path-node">
                          <strong>{node.id}</strong> ({node.type})
                        </span>
                        {nodeIdx < path.edges.length && (
                          <span className="path-edge">
                            &rarr; {path.edges[nodeIdx].relationship} &rarr;
                          </span>
                        )}
                      </span>
                    ))}
                  </div>
                </div>
              ))
            )}
          </div>
        )}
      </section>

      <div className="two-col">
        <section className="card">
          <h3>Direct Neighbors</h3>
          {!neighbors ? (
            <p className="muted">Click "Inspect Neighbors &amp; Downstream" to view direct links.</p>
          ) : (
            <div style={{ fontSize: "13px" }}>
              <p>
                <strong>{neighbors.entity.id}</strong> ({neighbors.entity.type}) — {neighbors.entity.label}
              </p>
              <p className="muted">
                Incoming: {neighbors.incoming_count} | Outgoing: {neighbors.outgoing_count}
              </p>
              <ul>
                {neighbors.outgoing.slice(0, 12).map((item, idx) => (
                  <li key={idx}>
                    [{item.edge.relationship}] &rarr; <strong>{item.node.id}</strong> ({item.node.type})
                  </li>
                ))}
              </ul>
            </div>
          )}
        </section>

        <section className="card">
          <h3>Downstream Exposure (Up to 3 Hops)</h3>
          {!downstream ? (
            <p className="muted">Run an entity inspection to see downstream exposed components, products, and orders.</p>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>Entity</th>
                  <th>Type</th>
                  <th>Hops</th>
                </tr>
              </thead>
              <tbody>
                {downstream.entities.slice(0, 15).map((item) => (
                  <tr key={item.entity.id}>
                    <td><strong>{item.entity.id}</strong> — {item.entity.label}</td>
                    <td>{item.entity.type}</td>
                    <td>{item.hops}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>
      </div>
    </div>
  );
}
