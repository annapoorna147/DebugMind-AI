import { useEffect, useState } from "react";
import Editor from "@monaco-editor/react";
import {
  Activity, AlertCircle, Bug, CheckCircle2,
  Code2, FileCode2, Gauge, Code2 as Github, History, LayoutDashboard,
  Loader2, Play, RefreshCw, ShieldCheck, Sparkles, Wrench,
  Zap, Copy, Terminal, Menu, X
} from "lucide-react";
import { checkBackend, debugCode, fixCode } from "./services/api";

const starterCode = `def calculate_average(numbers):
    total = sum(numbers)
    count = len(numbers)

    if count == 0:
        return None

    return total / count


def process_data(values=[]):
    values.append(100)
    return calculate_average(values)


result = process_data()
print(result)
`;

function App() {
  const [code, setCode] = useState(starterCode);
  const [backendStatus, setBackendStatus] = useState("checking");
  const [loading, setLoading] = useState(false);
  const [fixLoading, setFixLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [activeTab, setActiveTab] = useState("overview");
  const [mobileMenu, setMobileMenu] = useState(false);
  const [message, setMessage] = useState("");
  const [history, setHistory] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("debugmind-history") || "[]");
    } catch {
      return [];
    }
  });
  const [showHistory, setShowHistory] = useState(false);

  useEffect(() => {
    localStorage.setItem("debugmind-history", JSON.stringify(history));
  }, [history]);

  useEffect(() => {
    checkBackend()
      .then(() => setBackendStatus("connected"))
      .catch(() => setBackendStatus("disconnected"));
  }, []);

  const handleDebug = async () => {
    if (!code.trim()) {
      setMessage("Please enter some Python code first.");
      return;
    }

    setLoading(true);
    setMessage("");
    setActiveTab("overview");

    try {
      const data = await debugCode(code);
      setResult(data);

      if (data.status === "completed") {
        const entry = {
          id: `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
          createdAt: new Date().toISOString(),
          code,
          result: data,
        };

        setHistory((previous) => [entry, ...previous].slice(0, 50));
      }

      setMessage("Analysis completed successfully.");
    } catch (error) {
      setMessage(
        error.response?.data?.detail ||
        "Unable to analyze code. Check your backend connection."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleFix = async () => {
    if (!code.trim()) {
      setMessage("Please enter some Python code first.");
      return;
    }

    setFixLoading(true);
    setMessage("");

    try {
      const data = await fixCode(code);
      const fixResult = data.fix_result;

      if (fixResult?.status === "completed" &&
          typeof fixResult.fixed_code === "string") {
        setCode(fixResult.fixed_code);
        setResult(null);
        setActiveTab("overview");
        setMessage(
          `${fixResult.total_fixes} safe fix(es) applied successfully. Run Analyze with AI again to verify.`
        );
      } else {
        setMessage(
          fixResult?.message || "No applicable safe fixes were found."
        );
      }
    } catch (error) {
      setMessage(
        error.response?.data?.detail ||
        "Safe fixing failed. Check your backend connection."
      );
    } finally {
      setFixLoading(false);
    }
  };

  const findings = result?.findings || [];
  const quality = result?.code_quality?.summary;
  const ai = result?.ai_analysis;

  const severityCounts = findings.reduce(
    (counts, finding) => {
      const severity = String(finding.severity || "info").toLowerCase();
      if (Object.prototype.hasOwnProperty.call(counts, severity)) {
        counts[severity] += 1;
      }
      return counts;
    },
    { error: 0, warning: 0, info: 0 }
  );

  const severityTotal = severityCounts.error +
    severityCounts.warning + severityCounts.info;

  const loadHistoryEntry = (entry) => {
    setCode(entry.code);
    setResult(entry.result);
    setActiveTab("overview");
    setShowHistory(false);
    setMessage("Previous analysis restored successfully.");
  };

  const deleteHistoryEntry = (id) => {
    setHistory((previous) => previous.filter((entry) => entry.id !== id));
  };

  const clearHistory = () => {
    setHistory([]);
  };

  const copyCode = async () => {
    try {
      await navigator.clipboard.writeText(code);
      setMessage("Code copied to clipboard.");
    } catch {
      setMessage("Could not access clipboard.");
    }
  };

  const resetWorkspace = () => {
    setCode(starterCode);
    setResult(null);
    setMessage("Workspace reset.");
  };

  const navItems = [
    { label: "Workspace", icon: LayoutDashboard },
    { label: "Code Analysis", icon: Code2 },
    { label: "History", icon: History },
  ];

  return (
    <div className="app-shell">
      {mobileMenu && (
        <button
          className="mobile-overlay"
          aria-label="Close navigation"
          onClick={() => setMobileMenu(false)}
        />
      )}

      <aside className={`sidebar ${mobileMenu ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-icon"><Bug size={21} /></div>
          <div>
            <div className="brand-name">DebugMind<span> AI</span></div>
            <div className="brand-caption">INTELLIGENT DEBUGGING</div>
          </div>
          <button className="mobile-close" onClick={() => setMobileMenu(false)}>
            <X size={19} />
          </button>
        </div>

        <div className="sidebar-section">MENU</div>
        <nav className="nav-list">
          {navItems.map(({ label, icon: Icon }, index) => (
            <button
              key={label}
              className={`nav-item ${index === 0 ? "nav-active" : ""}`}
              onClick={() => {
                if (index === 1) setActiveTab("overview");
                if (index === 2) setShowHistory(true);
                setMobileMenu(false);
              }}
            >
              <Icon size={18} />
              <span>{label}</span>
              {index === 0 && <span className="nav-dot" />}
            </button>
          ))}
        </nav>

        <div className="sidebar-section tools-heading">INTELLIGENCE TOOLS</div>
        <div className="tool-list">
          <div className="tool-item"><Bug size={17} /> Bug Detection</div>
          <div className="tool-item"><Sparkles size={17} /> AI Root Cause</div>
          <div className="tool-item"><Wrench size={17} /> Safe Fix Engine</div>
          <div className="tool-item"><Gauge size={17} /> Quality Analytics</div>
        </div>

        <div className="sidebar-bottom">
          <div className="sidebar-status">
            <span className={`status-indicator ${backendStatus}`} />
            <div>
              <strong>Backend API</strong>
              <small>
                {backendStatus === "connected"
                  ? "Connected"
                  : backendStatus === "checking"
                    ? "Checking..."
                    : "Disconnected"}
              </small>
            </div>
            <RefreshCw
              size={15}
              className="refresh-icon"
              onClick={() => {
                setBackendStatus("checking");
                checkBackend()
                  .then(() => setBackendStatus("connected"))
                  .catch(() => setBackendStatus("disconnected"));
              }}
            />
          </div>

          <a
            className="github-link"
            href="https://github.com/annapoorna147/DebugMind-AI"
            target="_blank"
            rel="noreferrer"
          >
            <Github size={17} /> View on GitHub
          </a>
          <div className="version">DEBUGMIND AI · VERSION 1.0</div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="topbar-left">
            <button className="mobile-menu" onClick={() => setMobileMenu(true)}>
              <Menu size={21} />
            </button>
            <div className="breadcrumb">Workspace <span>/</span> Python Debugger</div>
          </div>
          <div className="topbar-right">
            <div className={`connection-pill ${backendStatus}`}>
              <span className="status-indicator" />
              {backendStatus === "connected" ? "System online" :
                backendStatus === "checking" ? "Connecting" : "API offline"}
            </div>
            <div className="avatar">DM</div>
          </div>
        </header>

        <div className="page-content">
          <section className="welcome-row">
            <div>
              <div className="eyebrow"><Zap size={13} /> AI-POWERED DEVELOPMENT</div>
              <h1>Debugging <span>Workspace</span></h1>
              <p className="page-subtitle">
                Find bugs, understand root causes and improve your Python code.
              </p>
            </div>
            <button className="reset-button" onClick={resetWorkspace}>
              <RefreshCw size={15} /> Reset workspace
            </button>
          </section>

          <section className="metrics-grid">
            <MetricCard
              icon={<Activity size={19} />}
              label="Total findings"
              value={result ? result.total_findings ?? findings.length : "—"}
              detail={result ? "Latest analysis" : "Awaiting analysis"}
              color="purple"
            />
            <MetricCard
              icon={<Gauge size={19} />}
              label="Maintainability"
              value={quality ? `${quality.maintainability_score}/100` : "—"}
              detail={quality?.maintainability_rating || "Code health score"}
              color="blue"
            />
            <MetricCard
              icon={<Code2 size={19} />}
              label="Avg. complexity"
              value={quality?.average_complexity ?? "—"}
              detail="Cyclomatic estimate"
              color="cyan"
            />
            <MetricCard
              icon={<AlertCircle size={19} />}
              label="Technical debt"
              value={quality ? `${quality.technical_debt_minutes}m` : "—"}
              detail="Estimated remediation"
              color="orange"
            />
          </section>

          <section className="workspace-grid">
            <div className="panel editor-panel">
              <div className="panel-header editor-header">
                <div className="panel-title">
                  <FileCode2 size={18} />
                  <strong>Code Editor</strong>
                  <span className="language-tag">PYTHON</span>
                </div>
                <div className="editor-actions">
                  <button title="Copy code" onClick={copyCode}><Copy size={15} /></button>
                  <button title="Reset code" onClick={resetWorkspace}><RefreshCw size={15} /></button>
                </div>
              </div>

              <div className="editor-meta">
                <span><span className="file-dot" /> main.py</span>
                <span>{code.split("\n").length} lines</span>
              </div>

              <div className="monaco-wrap">
                <Editor
                  height="430px"
                  language="python"
                  theme="vs-dark"
                  value={code}
                  onChange={(value) => setCode(value || "")}
                  options={{
                    minimap: { enabled: false },
                    fontSize: 13,
                    fontFamily: "'JetBrains Mono', 'SFMono-Regular', monospace",
                    lineNumbers: "on",
                    scrollBeyondLastLine: false,
                    automaticLayout: true,
                    tabSize: 4,
                    padding: { top: 18 },
                    roundedSelection: true,
                    cursorBlinking: "smooth",
                    smoothScrolling: true,
                    wordWrap: "on",
                  }}
                />
              </div>

              <div className="editor-footer">
                <span><Code2 size={14} /> Python 3</span>
                <span>UTF-8</span>
                <span>Ready to analyze</span>
              </div>

              <div className="action-bar">
                <button
                  className="debug-button"
                  onClick={handleDebug}
                  disabled={loading || backendStatus !== "connected"}
                >
                  {loading ? <Loader2 className="spin" size={17} /> : <Play size={16} fill="currentColor" />}
                  {loading ? "Analyzing..." : "Analyze with AI"}
                </button>
                <button
                  className="fix-button"
                  onClick={handleFix}
                  disabled={fixLoading || backendStatus !== "connected"}
                >
                  {fixLoading ? <Loader2 className="spin" size={17} /> : <ShieldCheck size={17} />}
                  {fixLoading ? "Applying..." : "Safe Fix"}
                </button>
              </div>
              {message && <div className="feedback-message">{message}</div>}
            </div>

            <div className="right-column">
              <div className="panel results-panel">
                <div className="panel-header">
                  <div className="panel-title">
                    <Sparkles size={18} />
                    <strong>Analysis Results</strong>
                  </div>
                  <span className="live-tag">LIVE</span>
                </div>

                <div className="result-tabs">
                  {["overview", "findings", "quality"].map((tab) => (
                    <button
                      key={tab}
                      className={activeTab === tab ? "tab-active" : ""}
                      onClick={() => setActiveTab(tab)}
                    >
                      {tab}
                    </button>
                  ))}
                </div>

                {!result ? (
                  <div className="empty-state">
                    <div className="empty-icon"><Terminal size={25} /></div>
                    <h3>Ready to analyze</h3>
                    <p>Run AI debugging to see findings, explanations and code quality insights here.</p>
                    <div className="empty-hint"><Play size={13} /> Click Analyze with AI</div>
                  </div>
                ) : activeTab === "findings" ? (
                  <div className="findings-list">
                    {findings.length ? findings.map((finding, index) => {
                      const recommendation = result.fix_recommendations?.recommendations?.find(
                        (item) => item.finding_index === index
                      );

                      return (
                        <div className="finding-item" key={`${finding.code || finding.category}-${index}`}>
                          <div className="finding-top">
                            <strong>{finding.code || finding.category || "Finding"}</strong>
                            <span className={`severity ${String(finding.severity || "info").toLowerCase()}`}>
                              {finding.severity || "info"}
                            </span>
                          </div>
                          <p>{finding.message}</p>
                          {finding.line && <small>Line {finding.line}</small>}

                          {recommendation && (
                            <div className="recommendation-card">
                              <div className="recommendation-heading">
                                <Wrench size={15} />
                                <strong>{recommendation.title}</strong>
                              </div>
                              <p>{recommendation.recommendation}</p>
                              {recommendation.example && (
                                <pre className="recommendation-example">
                                  <code>{recommendation.example}</code>
                                </pre>
                              )}
                              <span className="recommendation-type">
                                {recommendation.auto_fixable
                                  ? "Automatic fix supported"
                                  : "Manual correction recommended"}
                              </span>
                            </div>
                          )}
                        </div>
                      );
                    }) : <p className="no-findings"><CheckCircle2 size={17} /> No findings reported.</p>}
                  </div>
                ) : activeTab === "quality" ? (
                  <div className="quality-content">
                    {quality ? (
                      <>
                        <div className="score-ring">
                          <strong>{quality.maintainability_score}</strong>
                          <span>/ 100</span>
                        </div>
                        <h3>{quality.maintainability_rating} maintainability</h3>
                        <QualityRow label="Functions" value={quality.function_count} />
                        <QualityRow label="Average complexity" value={quality.average_complexity} />
                        <QualityRow label="Lines of code" value={quality.lines_of_code} />
                        <QualityRow label="Duplicate groups" value={result.code_quality.duplicate_blocks?.length ?? 0} />

                        <div className="quality-section">
                          <h4>Function complexity</h4>
                          {result.code_quality.functions?.length ? (
                            result.code_quality.functions.map((fn, index) => (
                              <div className="function-quality-item" key={`${fn.name}-${fn.line}-${index}`}>
                                <div>
                                  <strong>{fn.name}()</strong>
                                  <small>Line {fn.line}</small>
                                </div>
                                <div className="function-quality-score">
                                  <strong>{fn.complexity}</strong>
                                  <span className={`complexity-rating ${fn.rating}`}>
                                    {fn.rating}
                                  </span>
                                </div>
                              </div>
                            ))
                          ) : (
                            <p className="muted">No functions detected.</p>
                          )}
                        </div>

                        <div className="quality-section">
                          <h4>Duplicate functions</h4>
                          {result.code_quality.duplicate_blocks?.length ? (
                            result.code_quality.duplicate_blocks.map((group, index) => (
                              <div className="duplicate-quality-item" key={index}>
                                <strong>Duplicate group {index + 1}</strong>
                                <p>{group.message}</p>
                                <small>
                                  {group.functions?.join(", ") || "Function details unavailable"}
                                </small>
                              </div>
                            ))
                          ) : (
                            <p className="muted">No duplicate functions detected.</p>
                          )}
                        </div>

                        <div className="quality-section">
                          <h4>Estimated technical debt</h4>
                          <strong>{result.code_quality.summary?.technical_debt_minutes ?? 0} minutes</strong>
                          <p className="muted">Heuristic estimate based on detected code issues.</p>
                        </div>
                      </>
                    ) : <p className="muted">No quality data available.</p>}
                  </div>
                ) : (
                  <div className="overview-content">
                    <div className="analysis-status">
                      <CheckCircle2 size={17} />
                      <span>{result.summary || "Analysis completed."}</span>
                    </div>
                    <div className="overview-stat">
                      <span>Findings detected</span>
                      <strong>{result.total_findings ?? findings.length}</strong>
                    </div>

                    <div className="severity-analytics">
                      <div className="severity-analytics-header">
                        <strong>Severity distribution</strong>
                        <span>{severityTotal} classified</span>
                      </div>
                      <div className="severity-bars">
                        {[
                          { key: "error", label: "Errors" },
                          { key: "warning", label: "Warnings" },
                          { key: "info", label: "Info" },
                        ].map(({ key, label }) => (
                          <div className="severity-bar-row" key={key}>
                            <span>{label}</span>
                            <div className="severity-bar-track">
                              <div
                                className={`severity-bar-fill ${key}`}
                                style={{
                                  width: `${severityTotal ? (severityCounts[key] / severityTotal) * 100 : 0}%`,
                                }}
                              />
                            </div>
                            <strong>{severityCounts[key]}</strong>
                          </div>
                        ))}
                      </div>
                    </div>

                    <div className="overview-stat">
                      <span>AI provider</span>
                      <strong>{ai?.provider || "Not available"}</strong>
                    </div>
                    <div className="overview-stat">
                      <span>AI status</span>
                      <strong className={ai?.status === "success" ? "success-text" : ""}>
                        {ai?.status || "Unknown"}
                      </strong>
                    </div>
                    <div className="ai-explanation">
                      <div><Sparkles size={15} /> AI Explanation</div>
                      <p>{ai?.explanation || ai?.message || "No AI explanation was returned."}</p>
                    </div>
                    {findings.slice(0, 3).map((finding, index) => (
                      <div className="compact-finding" key={index}>
                        <AlertCircle size={15} />
                        <span>{finding.message}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="panel quick-panel">
                <div className="panel-header">
                  <div className="panel-title">
                    <Wrench size={17} />
                    <strong>Debugging Engines</strong>
                  </div>
                </div>
                <div className="engine-row">
                  <span className="engine-icon purple"><Bug size={15} /></span>
                  <div><strong>Static Bug Analyzer</strong><small>AST-based detection</small></div>
                  <CheckCircle2 size={16} className="engine-check" />
                </div>
                <div className="engine-row">
                  <span className="engine-icon blue"><Sparkles size={15} /></span>
                  <div><strong>Gemini AI Engine</strong><small>Intelligent explanations</small></div>
                  <CheckCircle2 size={16} className="engine-check" />
                </div>
                <div className="engine-row">
                  <span className="engine-icon green"><ShieldCheck size={15} /></span>
                  <div><strong>Safe Fix Engine</strong><small>Deterministic code fixes</small></div>
                  <CheckCircle2 size={16} className="engine-check" />
                </div>
              </div>
            </div>
          </section>

          <footer className="page-footer">
            <span>DebugMind AI <span className="footer-separator">·</span> Intelligent code analysis</span>
            <span>Built for developers, powered by AI</span>
          </footer>
        </div>

        {showHistory && (
          <div className="history-overlay" onClick={() => setShowHistory(false)}>
            <section
              className="history-modal"
              role="dialog"
              aria-modal="true"
              aria-labelledby="history-title"
              onClick={(event) => event.stopPropagation()}
            >
              <div className="history-modal-header">
                <div>
                  <h2 id="history-title">Analysis History</h2>
                  <p>{history.length} saved analysis records</p>
                </div>
                <div className="history-header-actions">
                  {history.length > 0 && (
                    <button className="history-clear" onClick={clearHistory}>
                      Clear history
                    </button>
                  )}
                  <button
                    className="history-close"
                    onClick={() => setShowHistory(false)}
                    aria-label="Close history"
                  >
                    <X size={19} />
                  </button>
                </div>
              </div>

              {history.length === 0 ? (
                <div className="history-empty">
                  <History size={34} />
                  <h3>No analyses saved yet</h3>
                  <p>Run Analyze with AI to start building your history.</p>
                </div>
              ) : (
                <div className="history-list">
                  {history.map((entry) => (
                    <article className="history-item" key={entry.id}>
                      <div className="history-item-info">
                        <strong>
                          {new Date(entry.createdAt).toLocaleString()}
                        </strong>
                        <p>
                          {entry.result?.total_findings ?? 0} findings
                          <span> · </span>
                          Maintainability:{" "}
                          {entry.result?.code_quality?.summary?.maintainability_score ?? "N/A"}
                        </p>
                        <code>
                          {entry.code.split("\n").slice(0, 2).join(" ").slice(0, 100)}
                        </code>
                      </div>
                      <div className="history-actions">
                        <button onClick={() => loadHistoryEntry(entry)}>
                          Open
                        </button>
                        <button
                          className="history-delete"
                          onClick={() => deleteHistoryEntry(entry.id)}
                          aria-label="Delete this analysis"
                        >
                          <X size={15} />
                        </button>
                      </div>
                    </article>
                  ))}
                </div>
              )}
            </section>
          </div>
        )}
      </main>
    </div>
  );
}

function MetricCard({ icon, label, value, detail, color }) {
  return (
    <div className="metric-card">
      <div className={`metric-icon ${color}`}>{icon}</div>
      <div className="metric-label">{label}</div>
      <div className="metric-value">{value}</div>
      <div className="metric-detail">{detail}</div>
    </div>
  );
}

function QualityRow({ label, value }) {
  return (
    <div className="quality-row">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

export default App;
