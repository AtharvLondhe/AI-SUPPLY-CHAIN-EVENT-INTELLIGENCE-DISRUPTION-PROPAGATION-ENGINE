import { useEffect, useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import { api } from "../api";

const NAV_ITEMS = [
  { to: "/", label: "Global Overview", end: true },
  { to: "/events", label: "Event Intelligence" },
  { to: "/entities", label: "Entity Resolution" },
  { to: "/graph", label: "Graph & Paths" },
  { to: "/scenarios", label: "What-If Scenarios" },
];

export default function Layout() {
  const [apiUp, setApiUp] = useState(null);

  useEffect(() => {
    api
      .health()
      .then(() => setApiUp(true))
      .catch(() => setApiUp(false));
  }, []);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <h1>Supply Chain Intelligence</h1>
          <p>Disruption &amp; Propagation MVP</p>
        </div>
        {NAV_ITEMS.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end}
            className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}
          >
            {item.label}
          </NavLink>
        ))}
      </aside>

      <div className="main-area">
        <header className="topbar">
          <div className="topbar-title">Consumer Electronics Manufacturing Network</div>
          <span className={`status-pill ${apiUp ? "status-ok" : "status-down"}`}>
            {apiUp === null ? "Checking API..." : apiUp ? "API Connected" : "API Offline"}
          </span>
        </header>
        <main className="page-content">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
