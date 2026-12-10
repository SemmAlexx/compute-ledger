import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

type Warehouse = {
  id: string;
  name: string;
  compute: string;
  attributed: string;
  idle: string;
  unknown: string;
  idle_ratio: string | null;
  hours: number;
  known_hours: number;
};
type Report = {
  id: string;
  label: string;
  bundle_sha256: string;
  window: {
    start: string;
    end: string;
    exported_at: string;
    settled_through: string;
  };
  price: { per_credit: string | null; currency: string };
  totals: {
    compute: string;
    attributed: string;
    idle: string;
    unknown: string;
    modeled_compute_cost: string | null;
    metered_hours: number;
    warehouses: number;
  };
  warehouses: Warehouse[];
  findings: {
    kind: string;
    title: string;
    detail: string;
    refs: string[];
    credits: string | null;
    warehouse_id: string;
  }[];
  policies: {
    name: string;
    type: string;
    auto_suspend: string | null;
    ref: string;
  }[];
  warnings: string[];
  limitations: string[];
  sources: { file: string; sha256: string; records: number }[];
  evidence: {
    ref: string;
    warehouse_id: string;
    warehouse: string;
    start: string;
    compute: string;
    idle: string | null;
    status: string;
  }[];
  queries: {
    id: string;
    warehouse: string;
    tag: string;
    credits: string;
    ref: string;
  }[];
  groups: {
    warehouse_id: string;
    tag: string;
    credits: string;
    count: number;
  }[];
};
type Summary = Pick<Report, "id" | "label" | "window" | "totals">;
type View = "Overview" | "Query costs" | "Evidence" | "Method";
const n = (value: string | number | null, digits = 2) =>
  value === null
    ? "—"
    : Number(value).toLocaleString("en-US", { maximumFractionDigits: digits });
const day = (value: string) =>
  new Date(value).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    timeZone: "UTC",
  });
async function api(path: string, init?: RequestInit) {
  const response = await fetch(path, init);
  const result = await response.json();
  if (!response.ok)
    throw new Error(
      typeof result.detail === "string"
        ? result.detail
        : "The request could not be completed.",
    );
  return result;
}
function App() {
  const [reports, setReports] = useState<Summary[]>([]),
    [report, setReport] = useState<Report | null>(null);
  const [view, setView] = useState<View>("Overview"),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  const [importing, setImporting] = useState(false),
    [files, setFiles] = useState<File[]>([]),
    [scenario, setScenario] = useState(25);
  const [filter, setFilter] = useState(""),
    [evidenceWarehouse, setEvidenceWarehouse] = useState("all");
  const [confirmDelete, setConfirmDelete] = useState(false);
  async function refresh() {
    setReports(await api("/api/reports"));
  }
  useEffect(() => {
    refresh().catch((e) => setError(e.message));
  }, []);
  async function act(fn: () => Promise<void>) {
    setBusy(true);
    setError("");
    try {
      await fn();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Unable to complete request.");
    } finally {
      setBusy(false);
    }
  }
  async function loadDemo(name: string) {
    await act(async () => {
      setReport(await api("/api/examples/" + name, { method: "POST" }));
      await refresh();
      setView("Overview");
      setEvidenceWarehouse("all");
    });
  }
  async function select(id: string) {
    await act(async () => {
      setReport(await api("/api/reports/" + id));
      setView("Overview");
      setConfirmDelete(false);
      setEvidenceWarehouse("all");
    });
  }
  async function importFiles() {
    await act(async () => {
      const names = files.map((f) => f.name);
      if (
        new Set(names).size !== files.length ||
        !names.includes("manifest.json") ||
        !names.includes("metering.csv")
      )
        throw new Error(
          "Select manifest.json, metering.csv, and optional queries.csv / policies.csv together.",
        );
      if (
        files.some((f) => f.size > 1500000) ||
        files.reduce((s, f) => s + f.size, 0) > 4500000
      )
        throw new Error("Selected files exceed the local import limits.");
      if (
        names.some(
          (name) =>
            ![
              "manifest.json",
              "metering.csv",
              "queries.csv",
              "policies.csv",
            ].includes(name),
        )
      )
        throw new Error(
          "Only the four documented export filenames are accepted.",
        );
      const decode = async (file: File) =>
        new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(
          await file.arrayBuffer(),
        );
      const manifest = JSON.parse(
        (await decode(files.find((f) => f.name === "manifest.json")!)).replace(
          /^\uFEFF/,
          "",
        ),
      );
      const contents: Record<string, string> = {};
      for (const file of files.filter((f) => f.name.endsWith(".csv")))
        contents[file.name] = await decode(file);
      const next = await api("/api/reports", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...manifest, files: contents }),
      });
      setReport(next);
      await refresh();
      setImporting(false);
      setView("Overview");
      setFiles([]);
      setEvidenceWarehouse("all");
    });
  }
  const total = report ? Number(report.totals.compute) : 0;
  const hypothetical = report
    ? (Number(report.totals.idle) * scenario) / 100
    : 0;
  const filtered =
    report?.queries.filter((q) =>
      [q.id, q.warehouse, q.tag]
        .join(" ")
        .toLowerCase()
        .includes(filter.toLowerCase()),
    ) ?? [];
  return (
    <div className="app">
      <aside className="sidebar">
        <a className="brand" href="/" aria-label="CreditLens home">
          <span className="brandmark">◈</span> CreditLens
          <span className="brand-dot" />
        </a>
        <div className="workspace">
          <span className="avatar">N</span>
          <div>
            Local workspace<small>Compute intelligence</small>
          </div>
          <span className="local-dot" />
        </div>
        <div className="nav-label">WORKBENCH</div>
        <nav aria-label="Workbench">
          {(["Overview", "Query costs", "Evidence", "Method"] as View[]).map(
            (label, i) => (
              <button
                key={label}
                aria-label={label}
                className={view === label ? "active" : ""}
                onClick={() => setView(label)}
              >
                <span aria-hidden="true">{["◫", "↗", "▤", "⊙"][i]}</span>
                {label}
                {label === "Evidence" && report && (
                  <small>{report.totals.metered_hours}</small>
                )}
              </button>
            ),
          )}
        </nav>
        <div className="nav-label history-label">
          SAVED REPORTS <span>{reports.length}</span>
        </div>
        <div className="history">
          {reports.map((r) => (
            <button
              className={report?.id === r.id ? "selected" : ""}
              key={r.id}
              onClick={() => select(r.id)}
              disabled={busy}
            >
              <span>{r.label.replace("Synthetic · ", "")}</span>
              <small>
                {day(r.window.start)} · {n(r.totals.compute)} credits
              </small>
            </button>
          ))}
          {!reports.length && <p>Your imports stay on this device.</p>}
        </div>
        <div className="sidebar-foot">
          <span className="local-dot" /> Offline analysis
          <small>No credentials. No cloud changes.</small>
          <a
            href="https://github.com/SemmAlexx/creditlens"
            target="_blank"
            rel="noreferrer"
          >
            Source & documentation ↗
          </a>
        </div>
      </aside>
      <main>
        <header className="topbar">
          <span>
            Workspace <b>/</b> {view}
          </span>
          <span className="pill">
            <i /> Export-only mode
          </span>
        </header>
        <div className="content">
          <div className="page-title">
            <div>
              <p className="eyebrow">SNOWFLAKE / FINOPS</p>
              <h1>
                {view === "Overview"
                  ? "Make every credit visible."
                  : view === "Query costs"
                    ? "Follow the expensive work."
                    : view === "Evidence"
                      ? "Inspect the source records."
                      : "Know what the numbers mean."}
              </h1>
              <p className="subtitle">
                {view === "Overview"
                  ? "Separate observed compute from assumptions. Start with the evidence."
                  : view === "Query costs"
                    ? "Rank settled query attribution without reallocating idle warehouse spend."
                    : view === "Evidence"
                      ? "Every metering observation retains its export record and file fingerprint."
                      : "A narrow, reproducible analysis with explicit boundaries."}
              </p>
            </div>
            <button className="primary" onClick={() => setImporting(true)}>
              ＋ Import exports
            </button>
          </div>
          {error && (
            <div role="alert" className="error">
              <strong>Import or request failed</strong>
              <p>{error}</p>
              <button onClick={() => setError("")}>Dismiss</button>
            </div>
          )}
          {importing && (
            <section className="import-panel" aria-label="Import exports">
              <div className="section-head">
                <div>
                  <h2>Bring your metadata</h2>
                  <p>
                    Select manifest.json and the documented CSV files. SQL text
                    and extra columns are refused.
                  </p>
                </div>
                <button
                  aria-label="Close import"
                  onClick={() => setImporting(false)}
                >
                  ×
                </button>
              </div>
              <input
                aria-label="Export files"
                type="file"
                multiple
                accept=".json,.csv"
                onChange={(e) => setFiles(Array.from(e.target.files ?? []))}
              />
              <p className="muted">
                Required: manifest.json + metering.csv. Optional: queries.csv +
                policies.csv. Files are processed locally; normalized report
                metadata is saved on this device.
              </p>
              <button
                className="primary"
                disabled={busy || !files.length}
                onClick={importFiles}
              >
                {busy ? "Analyzing…" : "Analyze selected files"}
              </button>
            </section>
          )}
          {!report ? (
            <section className="empty">
              <div className="empty-icon">◈</div>
              <p className="eyebrow">A CLEARER COMPUTE REVIEW</p>
              <h2>From metadata to a defensible conversation.</h2>
              <p>
                Inspect warehouse credits, surface review candidates, and carry
                the evidence into a client discussion.
              </p>
              <button
                className="primary"
                disabled={busy}
                onClick={() => loadDemo("baseline")}
              >
                {busy ? "Loading…" : "Explore synthetic example"}
              </button>
              <p className="muted">
                96 warehouse hours · 4 warehouses · No account connection
              </p>
            </section>
          ) : (
            <>
              <div className="reportbar">
                <div>
                  <span className="label-tag">
                    {report.label.startsWith("Synthetic")
                      ? "SYNTHETIC EXAMPLE"
                      : "IMPORTED REPORT"}
                  </span>
                  <strong>{report.label.replace("Synthetic · ", "")}</strong>
                  <span>
                    {day(report.window.start)} — {day(report.window.end)} · UTC
                  </span>
                </div>
                <div className="export-links" aria-label="Export report">
                  {["html", "json", "csv"].map((ext) => (
                    <a
                      key={ext}
                      href={"/api/reports/" + report.id + "." + ext}
                      download
                    >
                      {ext.toUpperCase()} ↗
                    </a>
                  ))}
                </div>
              </div>
              {view === "Overview" && (
                <>
                  <div className="metrics">
                    <Metric
                      label="Observed compute"
                      value={n(report.totals.compute)}
                      unit="credits"
                      note={`${report.totals.metered_hours} exported warehouse hours`}
                    />
                    <Metric
                      label="Settled idle"
                      value={n(report.totals.idle)}
                      unit="credits"
                      note="A review opportunity, not promised savings"
                    />
                    <Metric
                      label="Unknown split"
                      value={n(report.totals.unknown)}
                      unit="credits"
                      note="Null or recent attribution stays unknown"
                    />
                    <Metric
                      label="Modeled compute value"
                      value={
                        report.totals.modeled_compute_cost === null
                          ? "—"
                          : n(report.totals.modeled_compute_cost)
                      }
                      unit={report.price.currency}
                      note={
                        report.price.per_credit === null
                          ? "No credit price supplied"
                          : `${report.price.per_credit} / credit · user assumption`
                      }
                    />
                  </div>
                  <div className="overview-grid">
                    <section className="panel distribution">
                      <div className="section-head">
                        <div>
                          <h2>Where the credits went</h2>
                          <p>Observed compute, split by evidence status</p>
                        </div>
                        <span className="tiny-label">
                          {report.totals.warehouses} WAREHOUSES
                        </span>
                      </div>
                      <div className="legend">
                        <span>
                          <i className="attributed" />
                          Query execution
                        </span>
                        <span>
                          <i className="idle" />
                          Settled idle
                        </span>
                        <span>
                          <i className="unknown" />
                          Unknown
                        </span>
                      </div>
                      <div
                        className="warehouse-chart"
                        role="img"
                        aria-label="Warehouse compute credits split into query execution, settled idle and unknown"
                      >
                        {report.warehouses.map((w) => (
                          <div className="chart-row" key={w.id}>
                            <div>
                              <strong>{w.name}</strong>
                              <small>{n(w.compute)} cr</small>
                            </div>
                            <div className="track">
                              {(["attributed", "idle", "unknown"] as const).map(
                                (k) => (
                                  <span
                                    key={k}
                                    className={k}
                                    style={{
                                      width: `${(Number(w[k]) / Math.max(...report.warehouses.map((v) => Number(v.compute)), 1)) * 100}%`,
                                    }}
                                    title={`${k}: ${w[k]} credits`}
                                  />
                                ),
                              )}
                            </div>
                            <small>
                              {w.known_hours}/{w.hours} settled
                            </small>
                          </div>
                        ))}
                      </div>
                      <div className="reconciliation">
                        <span className="check">✓</span>
                        <div>
                          <strong>All observed compute is accounted for</strong>
                          <p>
                            {n(report.totals.attributed)} attributed +{" "}
                            {n(report.totals.idle)} idle +{" "}
                            {n(report.totals.unknown)} unknown = {n(total)}{" "}
                            credits
                          </p>
                        </div>
                      </div>
                    </section>
                    <section className="scenario">
                      <p className="eyebrow">WHAT IF / USER ASSUMPTION</p>
                      <h2>
                        Test an opportunity.
                        <br /> Keep the caveat.
                      </h2>
                      <label htmlFor="scenario">
                        Hypothetical idle recovery <strong>{scenario}%</strong>
                      </label>
                      <input
                        id="scenario"
                        type="range"
                        min="0"
                        max="100"
                        step="5"
                        value={scenario}
                        onChange={(e) => setScenario(Number(e.target.value))}
                      />
                      <div className="scenario-value">
                        {n(hypothetical)} <span>credits</span>
                      </div>
                      <p>
                        {report.price.per_credit === null
                          ? "Add a price in the import manifest to model a currency value."
                          : `${n(hypothetical * Number(report.price.per_credit))} ${report.price.currency} at the supplied rate`}
                      </p>
                      <small>
                        For this observed window only. This scenario is not
                        measured savings, an invoice, or an annual forecast.
                      </small>
                    </section>
                  </div>
                  <section className="panel">
                    <div className="section-head">
                      <div>
                        <h2>The review queue</h2>
                        <p>
                          Prioritize a conversation before changing a workload
                        </p>
                      </div>
                      <span className="count">
                        {report.findings.length} candidates
                      </span>
                    </div>
                    <div className="findings">
                      {report.findings.map((f, i) => (
                        <article key={i}>
                          <span className={"finding-icon " + f.kind}>
                            {f.kind === "idle" ? "↗" : "◷"}
                          </span>
                          <div>
                            <span className="tiny-label">
                              {f.kind === "idle"
                                ? "OBSERVED PATTERN"
                                : "CURRENT SNAPSHOT"}
                            </span>
                            <h3>{f.title}</h3>
                            <p>{f.detail}</p>
                            <button
                              className="text-button"
                              onClick={() => {
                                setEvidenceWarehouse(f.warehouse_id);
                                setView(
                                  f.kind === "idle" ? "Evidence" : "Method",
                                );
                              }}
                            >
                              Review {f.refs.length} source{" "}
                              {f.refs.length === 1 ? "record" : "records"} →
                            </button>
                          </div>
                          {f.credits && (
                            <strong className="finding-value">
                              {n(f.credits)}
                              <small>idle credits</small>
                            </strong>
                          )}
                        </article>
                      ))}
                    </div>
                  </section>
                  <section className="scope-note">
                    <span>ⓘ</span>
                    <div>
                      <strong>Coverage is part of the result.</strong>
                      <p>
                        {report.warnings.length} data notes. Adaptive Warehouses
                        and recent hours can carry an unknown split. Missing
                        export hours do not prove zero spend.
                      </p>
                    </div>
                    <button
                      className="text-button"
                      onClick={() => setView("Method")}
                    >
                      Read the method →
                    </button>
                  </section>
                </>
              )}
              {view === "Query costs" && (
                <section className="panel">
                  <div className="section-head">
                    <div>
                      <h2>Query attribution</h2>
                      <p>
                        Fully covered, settled queries only. Costs are reported
                        independently of the hourly metering split.
                      </p>
                    </div>
                    <label className="search">
                      Filter queries
                      <input
                        value={filter}
                        onChange={(e) => setFilter(e.target.value)}
                        placeholder="Warehouse, tag or query ID"
                      />
                    </label>
                  </div>
                  <div className="tag-groups">
                    {report.groups.slice(0, 6).map((g, i) => (
                      <div key={i}>
                        <small>
                          {
                            report.warehouses.find(
                              (w) => w.id === g.warehouse_id,
                            )?.name
                          }
                        </small>
                        <strong>{g.tag}</strong>
                        <span>
                          {n(g.credits)} credits · {g.count} queries
                        </span>
                      </div>
                    ))}
                  </div>
                  <div className="table-scroll">
                    <table>
                      <thead>
                        <tr>
                          <th>Query ID</th>
                          <th>Warehouse</th>
                          <th>Query tag</th>
                          <th>Attributed credits</th>
                          <th>Evidence</th>
                        </tr>
                      </thead>
                      <tbody>
                        {filtered.slice(0, 500).map((q) => (
                          <tr key={q.id}>
                            <td>
                              <code>{q.id}</code>
                            </td>
                            <td>{q.warehouse}</td>
                            <td>{q.tag}</td>
                            <td>{n(q.credits, 6)}</td>
                            <td>{q.ref}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                  <p className="muted">
                    Showing {Math.min(filtered.length, 500)} of{" "}
                    {filtered.length} matching queries. Full JSON export
                    includes all accepted records. Short queries may be absent
                    from the Snowflake source view.
                  </p>
                </section>
              )}
              {view === "Evidence" && (
                <section className="panel">
                  <div className="section-head">
                    <div>
                      <h2>Metering evidence</h2>
                      <p>
                        CSV record positions include the header as record 1.
                      </p>
                    </div>
                    <label>
                      Warehouse
                      <select
                        value={evidenceWarehouse}
                        onChange={(e) => setEvidenceWarehouse(e.target.value)}
                      >
                        <option value="all">All warehouses</option>
                        {report.warehouses.map((w) => (
                          <option key={w.id} value={w.id}>
                            {w.name}
                          </option>
                        ))}
                      </select>
                    </label>
                  </div>
                  <div className="table-scroll">
                    <table>
                      <thead>
                        <tr>
                          <th>Source record</th>
                          <th>Warehouse</th>
                          <th>Hour (UTC)</th>
                          <th>Compute</th>
                          <th>Idle</th>
                          <th>Status</th>
                        </tr>
                      </thead>
                      <tbody>
                        {report.evidence
                          .filter(
                            (r) =>
                              evidenceWarehouse === "all" ||
                              r.warehouse_id === evidenceWarehouse,
                          )
                          .slice(0, 500)
                          .map((row) => (
                            <tr key={row.ref}>
                              <td>
                                <code>{row.ref}</code>
                              </td>
                              <td>{row.warehouse}</td>
                              <td>
                                {row.start.slice(0, 16).replace("T", " ")}
                              </td>
                              <td>{n(row.compute)}</td>
                              <td>{n(row.idle)}</td>
                              <td>
                                <span
                                  className={
                                    "status " +
                                    (row.status === "settled"
                                      ? "settled"
                                      : "unknown-status")
                                  }
                                >
                                  {row.status}
                                </span>
                              </td>
                            </tr>
                          ))}
                      </tbody>
                    </table>
                  </div>
                  <p className="muted">
                    Up to 500 rows shown. Export JSON for the complete evidence
                    set.
                  </p>
                </section>
              )}
              {view === "Method" && (
                <div className="method-grid">
                  <section className="panel">
                    <h2>Interpretation rules</h2>
                    <ol className="rules">
                      <li>
                        <strong>Keep null values unknown.</strong>
                        <p>
                          Idle = compute − attributed query execution, only
                          within the same settled, non-null metering hour.
                        </p>
                      </li>
                      <li>
                        <strong>Wait for source latency.</strong>
                        <p>
                          Use the supplied export timestamp minus eight hours.
                          More recent hours retain their compute total but no
                          idle claim.
                        </p>
                      </li>
                      <li>
                        <strong>Separate estimates from observations.</strong>
                        <p>
                          Currency values use your supplied rate; the recovery
                          slider is hypothetical. No annual extrapolation or
                          automatic changes.
                        </p>
                      </li>
                    </ol>
                    <h3>Data notes</h3>
                    <ul className="data-notes">
                      {report.warnings.map((w, i) => (
                        <li key={i}>{w}</li>
                      ))}
                    </ul>
                  </section>
                  <section className="panel">
                    <h2>Source fingerprints</h2>
                    <p>
                      Original CSV bytes are hashed, then discarded after
                      processing. The saved report contains normalized metadata.
                    </p>
                    {report.sources.map((s) => (
                      <div className="fingerprint" key={s.file}>
                        <strong>{s.file}</strong>
                        <small>{s.records} records</small>
                        <code>{s.sha256}</code>
                      </div>
                    ))}
                    <details>
                      <summary>Bundle fingerprint</summary>
                      <code className="digest">{report.bundle_sha256}</code>
                    </details>
                    <p className="muted">
                      Exported at {report.window.exported_at}. Settlement cutoff{" "}
                      {report.window.settled_through}.
                    </p>
                  </section>
                  <section className="panel wide">
                    <h2>Current policy snapshot</h2>
                    <div className="table-scroll">
                      <table>
                        <thead>
                          <tr>
                            <th>Source record</th>
                            <th>Warehouse</th>
                            <th>Type</th>
                            <th>Auto-suspend (seconds)</th>
                          </tr>
                        </thead>
                        <tbody>
                          {report.policies.map((p) => (
                            <tr key={p.ref}>
                              <td>{p.ref}</td>
                              <td>{p.name}</td>
                              <td>{p.type}</td>
                              <td>{p.auto_suspend ?? "NULL"}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                    <h3>Scope boundaries</h3>
                    <ul className="data-notes">
                      {report.limitations.map((l, i) => (
                        <li key={i}>{l}</li>
                      ))}
                    </ul>
                    <p>
                      <a
                        href="https://docs.snowflake.com/en/sql-reference/account-usage/warehouse_metering_history"
                        target="_blank"
                        rel="noreferrer"
                      >
                        Snowflake metering reference ↗
                      </a>{" "}
                      ·{" "}
                      <a
                        href="https://docs.snowflake.com/en/sql-reference/account-usage/query_attribution_history"
                        target="_blank"
                        rel="noreferrer"
                      >
                        Query attribution reference ↗
                      </a>
                    </p>
                  </section>
                </div>
              )}
              <footer>
                <span>
                  CreditLens <b>·</b> Evidence before optimization
                </span>
                <div>
                  {confirmDelete ? (
                    <>
                      <span>Remove this saved report?</span>
                      <button
                        className="danger"
                        disabled={busy}
                        onClick={() =>
                          act(async () => {
                            await api("/api/reports/" + report.id, {
                              method: "DELETE",
                            });
                            setReport(null);
                            setConfirmDelete(false);
                            await refresh();
                          })
                        }
                      >
                        Confirm delete
                      </button>
                      <button onClick={() => setConfirmDelete(false)}>
                        Cancel
                      </button>
                    </>
                  ) : (
                    <button onClick={() => setConfirmDelete(true)}>
                      Delete report
                    </button>
                  )}
                  <button disabled={busy} onClick={() => loadDemo("reviewed")}>
                    Load partial example
                  </button>
                </div>
              </footer>
            </>
          )}
        </div>
      </main>
    </div>
  );
}
function Metric({
  label,
  value,
  unit,
  note,
}: {
  label: string;
  value: string;
  unit: string;
  note: string;
}) {
  return (
    <section className="metric">
      <p>{label}</p>
      <strong>
        {value} <span>{unit}</span>
      </strong>
      <small>{note}</small>
    </section>
  );
}
createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
