import { marked } from "marked";
import DOMPurify from "dompurify";
import { useState } from "react";
import ReactMarkdown from "react-markdown";
import "./App.css";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
  Legend
} from "recharts";

const API = import.meta.env.VITE_API_URL;

const suggestedQuestions = [
  "Which product generates the highest revenue?",
  "Which product generates the highest profit?",
  "Compare all products based on quantity sold.",
  "Which products have high sales but relatively low profit?",
  "What should the business owner investigate next?",
  "What additional data should the owner collect?"
];


function BusinessChart({ chart }) {
  if (!chart || !chart.labels || !chart.values) {
    return <p>No chart data available.</p>;
  }

  const data = chart.labels.map((label, index) => ({
    name: label,
    value: Number(chart.values[index] ?? 0)
  }));

  return (
    <div className="chart-card">
      <h3>{chart.title || "Business Performance"}</h3>

      <ResponsiveContainer width="100%" height={320}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="name" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Bar
            dataKey="value"
            name="Value"
            fill="#6366f1"
            radius={[6, 6, 0, 0]}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

function App() {
  const [file, setFile] = useState(null);
  const [profile, setProfile] = useState(null);
  const [question, setQuestion] = useState(
    "Compare all products based on total sales, total profit, and quantity sold. Identify the highest-performing product for each metric and suggest what the owner should investigate next."
  );
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [activeSection, setActiveSection] = useState("dashboard");
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [datasetId, setDatasetId] = useState(null);

  const products = profile?.product_analysis ?? [];
  const validation = result?.validation;
  const analysisText =
    typeof result?.analysis?.analysis === "string"
      ? result.analysis.analysis
      : "";


  async function uploadCSV() {
    if (!file) {
      setError("Please select a CSV file first.");
      return;
    }

    setLoading(true);
    setError("");
    setProfile(null);
    setResult(null);
    setDatasetId(null);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(`${API}/profile-csv`, {
        method: "POST",
        body: formData,
      });

      const responseText = await response.text();

      let data = {};
      try {
        data = responseText ? JSON.parse(responseText) : {};
      } catch {
        throw new Error("Server returned an invalid response.");
      }

      if (!response.ok) {
        throw new Error(
          data.detail || `Upload failed with status ${response.status}`
        );
      }

      setProfile(data.profile ?? data);
      setDatasetId(data.dataset_id ?? null);
      setError("");
    } catch (err) {
      setError(err.message || "Something went wrong during upload.");
    } finally {
      setLoading(false);
    }
  }


  async function analyzeBusiness() {
    if (!profile) {
      setError("Upload your CSV first.");
      return;
    }

    if (!question.trim()) {
      setError("Please enter a business question.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(`${API}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          dataset_id: datasetId,
          question
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Analysis failed.");
      }

      setResult(data);
    } catch (err) {
      setError(err.message || "Could not generate insights.");
    } finally {
      setLoading(false);
    }
  }


  function downloadReport() {
    if (!result || !profile) return;

    const escapeHTML = (value) =>
      String(value ?? "").replace(/[&<>"']/g, (char) => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;",
      })[char]);

    const formatNumber = (value) =>
      Number(value ?? 0).toLocaleString("en-IN");

    const products = profile.product_analysis ?? [];

    const productRows = products.map((product) => `
    <tr>
      <td>${escapeHTML(product.product)}</td>
      <td>${formatNumber(product.total_sales)}</td>
      <td>${formatNumber(product.total_profit)}</td>
      <td>${formatNumber(product.total_quantity)}</td>
    </tr>
  `).join("");

    const supportedClaims =
      validation?.validated_claims ?? [];

    const unverifiedClaims =
      validation?.unverified_details ?? [];

    const analysisText =
      result.analysis?.analysis ?? "No analysis available.";

    const formattedAnalysis = DOMPurify.sanitize(
      marked.parse(analysisText)
    );

    const reportHTML = `
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>BusinessRoot AI Report</title>

<style>
  body {
    font-family: Arial, sans-serif;
    background: #f1f5f9;
    color: #1e293b;
    margin: 0;
    padding: 35px 15px;
    line-height: 1.6;
  }

  .report {
    max-width: 900px;
    margin: auto;
    background: white;
    padding: 40px;
    border-radius: 14px;
  }

  .header {
    border-bottom: 3px solid #2563eb;
    padding-bottom: 20px;
    margin-bottom: 30px;
  }

  .brand {
    color: #2563eb;
    font-weight: bold;
    font-size: 17px;
  }

  h1 { margin-bottom: 5px; }
  h2 {
    font-size: 19px;
    margin-top: 30px;
    border-bottom: 1px solid #e2e8f0;
    padding-bottom: 8px;
  }

  .stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 15px;
  }

  .stat {
    background: #eff6ff;
    padding: 18px;
    border-radius: 9px;
  }

  .stat strong {
    display: block;
    font-size: 23px;
    color: #1d4ed8;
  }

  table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 15px;
  }

  th, td {
    padding: 12px;
    border-bottom: 1px solid #e2e8f0;
    text-align: left;
  }

  th { background: #eff6ff; }

  .analysis {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    background: #f8fafc;
    padding: 20px;
    border-radius: 9px;
  }

  .claim {
    padding: 9px 0;
    border-bottom: 1px solid #e2e8f0;
  }

  .supported { color: #15803d; }
  .unverified { color: #b45309; }

  .note {
    background: #fffbeb;
    padding: 14px;
    border-radius: 8px;
    margin-top: 15px;
    font-size: 13px;
  }

  footer {
    margin-top: 35px;
    border-top: 1px solid #e2e8f0;
    padding-top: 15px;
    color: #64748b;
    font-size: 12px;
  }

  @media (max-width: 600px) {
    .report { padding: 20px; }
    .stats { grid-template-columns: 1fr; }
  }

  @media print {
    body { background: white; padding: 0; }
    .report { box-shadow: none; padding: 15px; }
  }

  .analysis h1,
  .analysis h2,
  .analysis h3,
  .analysis h4 {
    color: #1e293b;
    margin-top: 22px;
    margin-bottom: 10px;
  }

  .analysis p {
    margin: 10px 0;
  }

  .analysis ul,
  .analysis ol {
    padding-left: 25px;
    margin: 10px 0;
  }

  .analysis li {
    margin-bottom: 7px;
  }

  .analysis strong {
    color: #0f172a;
  }

  .analysis hr {
    border: 0;
    border-top: 1px solid #e2e8f0;
    margin: 20px 0;
  }

  .analysis {
    line-height: 1.7;
    overflow-wrap: anywhere;
  }
</style>
</head>

<body>
<main class="report">

  <header class="header">
    <div class="brand">BUSINESSROOT AI</div>
    <h1>Business Intelligence Report</h1>
    <p>AI-powered business data analysis</p>
    <small>Generated: ${escapeHTML(new Date().toLocaleString())}</small>
  </header>

  <h2>01. Dataset Overview</h2>

  <div class="stats">
    <div class="stat">
      <strong>${formatNumber(profile.total_rows)}</strong>
      Total Records
    </div>

    <div class="stat">
      <strong>${formatNumber(profile.total_columns)}</strong>
      Total Columns
    </div>

    <div class="stat">
      <strong>${products.length}</strong>
      Products
    </div>
  </div>

  <p>Duplicate rows: ${formatNumber(profile.duplicate_rows)}</p>

  <h2>02. Product Performance</h2>

  <table>
    <thead>
      <tr>
        <th>Product</th>
        <th>Total Sales</th>
        <th>Total Profit</th>
        <th>Quantity Sold</th>
      </tr>
    </thead>
    <tbody>
      ${productRows || "<tr><td colspan='4'>No product data available</td></tr>"}
    </tbody>
  </table>

  <h2>03. Business Question</h2>
  <p>${escapeHTML(result.question)}</p>

  <h2>04. AI-Generated Analysis</h2>
  <div class="analysis">${formattedAnalysis}</div>

  <h2>05. Insight Validation</h2>

  <div class="stats">
    <div class="stat">
      <strong>${formatNumber(validation?.checks_performed)}</strong>
      Checks Performed
    </div>

    <div class="stat">
      <strong>${formatNumber(validation?.supported_claims)}</strong>
      Supported Claims
    </div>

    <div class="stat">
      <strong>${formatNumber(validation?.unverified_claims)}</strong>
      Unverified Claims
    </div>
  </div>

  <h3 class="supported">Supported Claims</h3>

  ${supportedClaims.map((claim) => `
    <div class="claim">
      ✓ ${escapeHTML(claim.claim)}:
      ${formatNumber(claim.expected_value)}
    </div>
  `).join("") || "<p>No supported claims.</p>"}

  <h3 class="unverified">Unverified Claims</h3>

  ${unverifiedClaims.map((claim) => `
    <div class="claim">
      ! ${escapeHTML(claim.claim)}:
      ${formatNumber(claim.expected_value)}
    </div>
  `).join("") || "<p>No unverified claims.</p>"}

  <div class="note">
    <strong>Validation limitation:</strong><br>
    ${escapeHTML(validation?.note ?? "Validation information unavailable.")}
  </div>

  <footer>
    BusinessRoot AI · Business Intelligence powered by AI
  </footer>

</main>
</body>
</html>
  `;

    const blob = new Blob([reportHTML], {
      type: "text/html;charset=utf-8",
    });

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = "BusinessRoot-AI-Report.html";

    document.body.appendChild(link);
    link.click();
    link.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }


  function goToSection(sectionId) {
    setActiveSection(sectionId);
    setMobileMenuOpen(false);

    document.getElementById(sectionId)?.scrollIntoView({
      behavior: "smooth",
      block: "start",
    });
  }

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileMenuOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-icon">B</div>
          <span>
            BusinessRoot<span className="brand-ai"> AI</span>
          </span>

          <button
            className="mobile-close"
            onClick={() => setMobileMenuOpen(false)}
            aria-label="Close menu"
          >
            ×
          </button>
        </div>

        <div className="side-label">WORKSPACE</div>

        <nav className="side-nav">
          <button
            className={`side-link ${activeSection === "dashboard" ? "active" : ""}`}
            onClick={() => goToSection("dashboard")}
          >
            <span className="nav-icon">▦</span>
            Dashboard
          </button>

          <button
            className={`side-link ${activeSection === "data-analysis" ? "active" : ""}`}
            onClick={() => goToSection("data-analysis")}
          >
            <span className="nav-icon">◈</span>
            Data Analysis
          </button>

          <button
            className={`side-link ${activeSection === "ai-insights" ? "active" : ""}`}
            onClick={() => goToSection("ai-insights")}
          >
            <span className="nav-icon">✳</span>
            AI Insights
          </button>

          <button
            className={`side-link ${activeSection === "validation" ? "active" : ""}`}
            onClick={() => goToSection("validation")}
          >
            <span className="nav-icon">✓</span>
            Validation
          </button>
        </nav>

        <div className="sidebar-bottom">
          <div className="engine-status">
            <span className="status-dot" />
            AI Engine Ready
          </div>
          <small>Powered by Gemini</small>
        </div>
      </aside>

      <main className="main-content" id="dashboard">
        <header className="topbar">
          <button
            className="mobile-menu-button"
            onClick={() => setMobileMenuOpen(true)}
          >
            ☰
          </button>

          <div className="topbar-title">
            <div className="breadcrumb">Workspace / Dashboard</div>
            <h1>Business Overview</h1>
          </div>

          <div className="top-status">
            <span className="status-dot" />
            System operational
          </div>
        </header>
        <section className="welcome">
          <div>
            <span className="eyebrow">
              AI-POWERED BUSINESS INTELLIGENCE
            </span>
            <h2>Turn your data into smarter decisions.</h2>
            <p>
              Upload your business dataset and get meaningful insights with AI.
            </p>
          </div>
          <div className="welcome-symbol">✳</div>
        </section>


        {error && (
          <div
            className="error-message"
            role="alert"
            style={{
              display: "block",
              background: "#fee2e2",
              color: "#991b1b",
              padding: "14px 18px",
              margin: "16px 0",
              borderRadius: "10px",
              border: "1px solid #fca5a5",
              fontWeight: 600,
            }}
          >
            ⚠️ {error}
          </div>
        )}


        <section className="section-heading">
          <div>
            <h2>Data workspace</h2>
            <p>Upload your CSV dataset to get started.</p>
          </div>
        </section>

        <section className="panel upload-panel">
          <div className="upload-icon">↑</div>

          <div className="upload-info">
            <h3>{file ? file.name : "Upload your business dataset"}</h3>
            <p>CSV files only · Maximum size 5 MB</p>
            {profile && (
              <span className="success-text">
                ✓ Dataset profiled successfully
              </span>
            )}
          </div>

          <label className="secondary-button">
            Browse file
            <input
              type="file"
              accept=".csv,text/csv"
              hidden
              onChange={(e) => {
                const selectedFile = e.target.files?.[0] ?? null;
                setFile(selectedFile);
                setProfile(null);
                setResult(null);
                setError("");
                setDatasetId(null);
              }}
            />
          </label>

          <button
            className="primary-button"
            onClick={uploadCSV}
            disabled={loading || !file}
          >
            {loading ? "Processing..." : "Upload dataset"}
          </button>
        </section>

        <section className="section-heading">
          <div>
            <h2>Dataset snapshot</h2>
            <p>A quick overview of your uploaded data.</p>
          </div>
        </section>

        <section className="stats-grid">
          <StatCard
            label="Total Records"
            value={profile?.total_rows ?? "—"}
            icon="▤"
          />
          <StatCard
            label="Total Columns"
            value={profile?.total_columns ?? "—"}
            icon="▦"
          />
          <StatCard
            label="Duplicate Rows"
            value={profile?.duplicate_rows ?? "—"}
            icon="◫"
          />
          <StatCard
            label="Products Found"
            value={profile ? products.length : "—"}
            icon="◇"
          />
        </section>

        {profile && (
          <>
            <section className="panel table-panel">
              <div className="panel-heading">
                <div>
                  <h3>CSV data preview</h3>
                  <p>
                    Showing first {profile.preview_rows?.length ?? 0} of{" "}
                    {profile.preview_total_rows ?? profile.total_rows ?? 0}{" "}
                    records
                  </p>
                </div>
                <span className="table-tag">Dataset preview</span>
              </div>

              {profile.preview_columns?.length > 0 &&
                profile.preview_rows?.length > 0 ? (
                <div className="table-scroll">
                  <table>
                    <thead>
                      <tr>
                        {profile.preview_columns.map((column) => (
                          <th key={column}>{column}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {profile.preview_rows.map((row, index) => (
                        <tr key={index}>
                          {profile.preview_columns.map((column) => (
                            <td key={column}>
                              {row[column] == null ? "—" : String(row[column])}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <p className="validation-note">
                  Preview data was not returned by the backend.
                </p>
              )}
            </section>

            {products.length > 0 && (
              <>
                <section className="panel table-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Product performance</h3>
                      <p>Aggregated figures from your dataset</p>
                    </div>
                    <span className="table-tag">
                      {products.length} products
                    </span>
                  </div>

                  <div className="table-scroll">
                    <table>
                      <thead>
                        <tr>
                          <th>Product</th>
                          <th>Total sales</th>
                          <th>Total profit</th>
                          <th>Quantity sold</th>
                        </tr>
                      </thead>
                      <tbody>
                        {products.map((product) => (
                          <tr key={product.product}>
                            <td className="product-name">{product.product}</td>
                            <td>
                              {Number(product.total_sales).toLocaleString()}
                            </td>
                            <td>
                              {Number(product.total_profit).toLocaleString()}
                            </td>
                            <td>
                              {Number(product.total_quantity).toLocaleString()}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </section>

                <section
                  className="charts-grid"
                  style={{ marginTop: "24px" }}
                >
                  <ProductChart
                    title="Total Sales"
                    data={products}
                    metric="total_sales"
                    color="#2563eb"
                  />
                  <ProductChart
                    title="Total Profit"
                    data={products}
                    metric="total_profit"
                    color="#16a34a"
                  />
                  <ProductChart
                    title="Quantity Sold"
                    data={products}
                    metric="total_quantity"
                    color="#f59e0b"
                  />
                </section>
              </>
            )}
          </>
        )}

        <section className="section-heading" id="data-analysis">
          <div>
            <h2>Ask BusinessRoot AI</h2>
            <p>Ask a question about your business data.</p>
          </div>
        </section>

        <section className="panel question-panel">
          <label htmlFor="business-question">Your business question</label>

          <textarea
            id="business-question"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Example: Which product generates the highest profit?"
          />

          <div className="suggested-questions">
            <p>Try asking:</p>

            {suggestedQuestions.map((item) => (
              <button
                type="button"
                key={item}
                className="question-chip"
                onClick={() => setQuestion(item)}
              >
                {item}
              </button>
            ))}
          </div>

          <div className="question-footer">
            <span>✳ Gemini AI analysis</span>
            <button
              className="primary-button"
              onClick={analyzeBusiness}
              disabled={loading || !profile || !question.trim()}
            >
              {loading ? "Generating insights..." : "Generate insights →"}
            </button>
          </div>

          {!profile && (
            <p className="validation-note">
              Upload a CSV dataset before generating insights.
            </p>
          )}
        </section>

        {loading && (
          <div className="panel">
            <p>BusinessRoot AI is processing your dataset. Please wait...</p>
          </div>
        )}

        {result && (
          <>
            <section className="section-heading" id="ai-insights">
              <div>
                <h2>AI-generated insights</h2>
                <p>Analysis based on your uploaded dataset.</p>
              </div>
              <button
                className="primary-button" style={{ margin: "8px" }}
                onClick={downloadReport}
              >
                ↓ Download Report
              </button>
            </section>

            <section className="panel analysis-panel">
              <div className="panel-heading">
                <h3>Business analysis</h3>
                <span className="ai-tag">✳ AI Report</span>
              </div>

              <div className="analysis-text markdown-report">
                {analysisText ? (
                  <ReactMarkdown>{analysisText}</ReactMarkdown>
                ) : (
                  "The analysis response did not contain report text."
                )}
              </div>
            </section>


            {/* HABIR CUSTOM ALGORITHM
            {result.habir?.status === "success" && (
              <section className="panel analysis-panel habir-panel">
                <div className="panel-heading">
                  <h3>HABIR — Custom Business Intelligence</h3>
                  <span className="ai-tag">Custom Algorithm</span>
                </div>

                <p>
                  Intent: {result.habir.classification?.intent}
                  {" · "}
                  Metric: {result.habir.classification?.primary_metric}
                </p>

                <h4>Ranked Business Insights</h4>

                {(result.habir.insight_ranking?.ranked_insights ?? []).map(
                  (item, index) => (
                    <div className="habir-item" key={index}>
                      <strong>{index + 1}. {item.title}</strong>
                      <p>{item.description}</p>
                      <span>
                        Priority: {item.priority} | Score: {item.priority_score}
                      </span>
                    </div>
                  )
                )}

                <h4>Root Cause Findings</h4>

                {(result.habir.root_cause_analysis?.investigation_findings ?? []).map(
                  (item, index) => (
                    <div className="habir-item" key={index}>
                      <strong>{item.factor}</strong>
                      <p>{item.evidence}</p>
                      {item.warning && <small>{item.warning}</small>}
                    </div>
                  )
                )}

                <p className="validation-note">
                  {result.habir.root_cause_analysis?.limitation}
                </p>
              </section>
            )} */}


            {/* BUSINESS VISUALIZATION */}
            {result.visualization?.charts?.length > 0 && (
              <section className="panel visualization-panel">
                <div className="panel-heading">
                  <h3>Business Visualizations</h3>
                  <span className="ai-tag">Data-driven Charts</span>
                </div>

                <div className="charts-grid">
                  {result.visualization.charts.map((chart, index) => (
                    <BusinessChart key={index} chart={chart} />
                  ))}
                </div>
              </section>
            )}


            <section className="panel validation-panel" id="validation" style={{ marginTop: "24px" }}>
              <div className="panel-heading">
                <div>
                  <h3>Insight validation</h3>
                  <p>
                    Checking AI-mentioned figures against dataset values.
                  </p>
                </div>
                <span className="success-pill">
                  {validation?.supported_claims ?? 0} supported
                </span>
              </div>

              {validation ? (
                <>
                  <div className="validation-stats">
                    <StatCard
                      label="Checks performed"
                      value={validation.checks_performed ?? 0}
                      icon="⌕"
                    />
                    <StatCard
                      label="Supported claims"
                      value={validation.supported_claims ?? 0}
                      icon="✓"
                    />
                    <StatCard
                      label="Unverified claims"
                      value={validation.unverified_claims ?? 0}
                      icon="!"
                    />
                  </div>

                  <h4 className="claim-heading">Supported numeric matches</h4>
                  <div className="claim-list">
                    {validation.validated_claims?.length > 0 ? (
                      validation.validated_claims.map((claim, index) => (
                        <div className="claim-row" key={index}>
                          <span className="claim-check">✓</span>
                          <span>{claim.claim}</span>
                          <strong>
                            {Number(claim.expected_value).toLocaleString()}
                          </strong>
                        </div>
                      ))
                    ) : (
                      <p className="validation-note">
                        No supported numeric matches were returned.
                      </p>
                    )}
                  </div>

                  <h4 className="claim-heading">Unverified numeric matches</h4>
                  <div className="claim-list">
                    {validation.unverified_details?.length > 0 ? (
                      validation.unverified_details.map((claim, index) => (
                        <div className="claim-row unverified-row" key={index}>
                          <span className="claim-warning">!</span>
                          <span>{claim.claim}</span>
                          <strong>
                            {Number(claim.expected_value).toLocaleString()}
                          </strong>
                        </div>
                      ))
                    ) : (
                      <p className="validation-note">
                        No unverified claims were returned.
                      </p>
                    )}
                  </div>

                  {validation.ignored_columns?.length > 0 && (
                    <p className="validation-note">
                      Ignored identifier columns:{" "}
                      {validation.ignored_columns.join(", ")}
                    </p>
                  )}

                  <p className="validation-note">
                    {validation.note}
                  </p>
                </>
              ) : (
                <p className="validation-note">
                  The analysis response did not include validation results.
                </p>
              )}
            </section>
          </>
        )}

        <footer>
          BusinessRoot AI · Business intelligence powered by AI
        </footer>
      </main>
    </div>
  );
}

function StatCard({ label, value, icon }) {
  return (
    <div className="stat-card">
      <div className="stat-icon">{icon}</div>
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
    </div>
  );
}

function ProductChart({ title, data, metric, color }) {
  const maxValue = Math.max(
    ...data.map((item) => Number(item[metric]) || 0),
    1
  );

  return (
    <div className="chart-card">
      <h3>{title}</h3>
      <div className="chart-list">
        {data.map((item) => {
          const value = Number(item[metric]) || 0;
          const percentage = (value / maxValue) * 100;

          return (
            <div className="chart-item" key={item.product}>
              <div className="chart-label">
                <span>{item.product}</span>
                <strong>{value.toLocaleString()}</strong>
              </div>
              <div className="chart-track">
                <div
                  className="chart-fill"
                  style={{
                    width: `${percentage}%`,
                    background: color,
                  }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default App;
