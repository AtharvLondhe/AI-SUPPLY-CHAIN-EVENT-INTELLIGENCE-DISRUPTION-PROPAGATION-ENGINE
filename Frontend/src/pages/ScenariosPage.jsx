export default function ScenariosPage() {
  return (
    <div>
      <div className="page-header">
        <div>
          <h2>What-If Scenario Workspace</h2>
          <p>Phase 7–9 module: compare baseline vs. mitigation scenarios once propagation models are connected.</p>
        </div>
      </div>

      <section className="card">
        <h3>Planned Scenario Comparisons (PRD Section 9)</h3>
        <table>
          <thead>
            <tr>
              <th>Scenario</th>
              <th>Status</th>
              <th>Planned Controls</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Supplier / Facility Outage (N days)</td>
              <td><span className="badge badge-Medium">Phase 7–9</span></td>
              <td>Select event, duration, and severity override</td>
            </tr>
            <tr>
              <td>Alternative Supplier Activation</td>
              <td><span className="badge badge-Medium">Phase 7–9</span></td>
              <td>Reroute critical component sourcing and compare product exposure</td>
            </tr>
            <tr>
              <td>Inventory Buffer Increase</td>
              <td><span className="badge badge-Medium">Phase 7–9</span></td>
              <td>Adjust buffer days and evaluate delay reduction</td>
            </tr>
          </tbody>
        </table>
      </section>
    </div>
  );
}
