import { BrowserRouter, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import EntitiesPage from "./pages/EntitiesPage";
import EventsPage from "./pages/EventsPage";
import GraphPage from "./pages/GraphPage";
import OverviewPage from "./pages/OverviewPage";
import ScenariosPage from "./pages/ScenariosPage";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<OverviewPage />} />
          <Route path="/events" element={<EventsPage />} />
          <Route path="/entities" element={<EntitiesPage />} />
          <Route path="/graph" element={<GraphPage />} />
          <Route path="/scenarios" element={<ScenariosPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
