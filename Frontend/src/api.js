const BASE_URL = import.meta.env.VITE_API_URL || "/api";

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const message = data.detail || data.message || `Request failed (${res.status})`;
    throw new Error(typeof message === "string" ? message : JSON.stringify(message));
  }
  return data;
}

export const api = {
  health: () => request("/health"),
  summary: () => request("/summary"),
  listEvents: (params = {}) => {
    const qs = new URLSearchParams(
      Object.entries(params).filter(([, v]) => v !== "" && v !== null && v !== undefined)
    ).toString();
    return request(`/events${qs ? `?${qs}` : ""}`);
  },
  extractEvent: (text) =>
    request("/events/extract", { method: "POST", body: JSON.stringify({ text }) }),
  createEventFromText: (payload) =>
    request("/events/from-text", { method: "POST", body: JSON.stringify(payload) }),
  listSuppliers: (limit = 25) => request(`/suppliers?limit=${limit}`),
  listFacilities: (limit = 25) => request(`/facilities?limit=${limit}`),
  listProducts: (limit = 25) => request(`/products?limit=${limit}`),
  listEntities: (params = {}) => {
    const qs = new URLSearchParams(
      Object.entries(params).filter(([, v]) => v !== "" && v !== null && v !== undefined)
    ).toString();
    return request(`/entities${qs ? `?${qs}` : ""}`);
  },
  syncEntities: () => request("/entities/sync", { method: "POST" }),
  resolveEntity: (payload) =>
    request("/entities/resolve", { method: "POST", body: JSON.stringify(payload) }),
  addAlias: (payload) =>
    request("/entities/aliases", { method: "POST", body: JSON.stringify(payload) }),
  graphSummary: () => request("/graph/summary"),
  graphNeighbors: (entityId) => request(`/graph/neighbors/${encodeURIComponent(entityId)}`),
  graphDownstream: (entityId, maxDepth = 3) =>
    request(`/graph/downstream/${encodeURIComponent(entityId)}?max_depth=${maxDepth}`),
  graphUpstream: (entityId, maxDepth = 3) =>
    request(`/graph/upstream/${encodeURIComponent(entityId)}?max_depth=${maxDepth}`),
  graphPath: (sourceId, targetId, maxDepth = 6) =>
    request(
      `/graph/path?source_id=${encodeURIComponent(sourceId)}&target_id=${encodeURIComponent(
        targetId
      )}&max_depth=${maxDepth}`
    ),
};
