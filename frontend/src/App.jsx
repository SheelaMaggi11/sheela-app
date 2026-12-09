import { useState } from "react";
import "./App.css";
const API = "http://127.0.0.1:8000";
const AGENTS = [
 { key: "ingestion", name: "Ingestion", info: "Reads the uploaded PDF and turns it into plain text." },
 { key: "matching", name: "Matching", info: "Splits the text into clauses and compares each one with the approved template." },
 { key: "generator", name: "Generator", info: "Adds an explanation for every finding. Uses the LLM when it is reachable, otherwise a plain sentence." },
 { key: "qa", name: "QA", info: "Checks that each suggestion points to a real template clause and matches its wording." },
 { key: "writer", name: "Writer", info: "Creates the Word report with the findings table and tracked changes." },
];
const FEATURES = [
 { icon: "⇄", title: "Template Matching", text: "Every contract clause is compared with the approved template to find missing or changed wording." },
 { icon: "✓", title: "QA-Checked Suggestions", text: "Each suggested fix is traced to its source clause and verified before review." },
 { icon: "🛡", title: "Reviewer Sign-off", text: "Accept or reject every finding, then download the Word report." },
];
function Row({ label, value }) {
 return (
<div className="kv">
<span>{label}</span>
<b>{value}</b>
</div>
 );
}
function AgentPanel({ agent, result, onDownload }) {
 const out = result && result.agents ? result.agents[agent.key] : null;
 return (
<section className="panel">
<h3>{agent.name} agent</h3>
<p className="muted">{agent.info}</p>
     {!out && <p className="hint">Run a review to see what this agent produced.</p>}
     {out && agent.key === "ingestion" && (
<>
<div className="kvs">
<Row label="Characters read" value={out.characters} />
<Row label="Words" value={out.words} />
</div>
<pre>{out.preview}</pre>
</>
     )}
     {out && agent.key === "matching" && (
<>
<div className="kvs">
<Row label="Contract clauses" value={out.clauses} />
<Row label="Template clauses" value={out.template_clauses} />
<Row label="Findings" value={out.findings} />
</div>
<ul className="list">
           {out.clause_list.map((c, i) => (
<li key={i}>
<b>{c.number}</b> {c.text}
</li>
           ))}
</ul>
<p className="muted">
           Showing the first {out.clause_list.length} of {out.clauses} clauses.
</p>
</>
     )}
     {out && agent.key === "generator" && (
<ul className="list">
         {out.explanations.map((e, i) => (
<li key={i}>
<b>Clause {e.clause}</b> {e.text}
</li>
         ))}
</ul>
     )}
     {out && agent.key === "qa" && (
<>
<div className="kvs">
<Row label="Passed" value={`${out.passed} of ${out.total}`} />
</div>
<ul className="list">
           {out.checks.map((c, i) => (
<li key={i}>
<b>Clause {c.clause}</b>{" "}
<span className={"badge " + (c.passed ? "pass" : "check")}>
                 {c.passed ? "Pass" : "Check"}
</span>
</li>
           ))}
</ul>
</>
     )}
     {out && agent.key === "writer" && (
<>
<div className="kvs">
<Row label="File" value={out.report} />
<Row label="Findings in report" value={out.rows} />
</div>
<button className="run" onClick={onDownload}>Download Word Report</button>
</>
     )}
</section>
 );
}
export default function App() {
 const [file, setFile] = useState(null);
 const [data, setData] = useState(null);
 const [decisions, setDecisions] = useState({});
 const [loading, setLoading] = useState(false);
 const [error, setError] = useState("");
 const [active, setActive] = useState(null);
 const run = async () => {
   if (!file) return;
   setLoading(true);
   setError("");
   setData(null);
   setDecisions({});
   const form = new FormData();
   form.append("file", file);
   try {
     const res = await fetch(`${API}/review`, { method: "POST", body: form });
     if (!res.ok) throw new Error("Server error " + res.status);
     setData(await res.json());
   } catch (e) {
     setError(e.message);
   }
   setLoading(false);
 };
 const download = async () => {
   const form = new FormData();
   form.append("file", file);
   const res = await fetch(`${API}/report`, { method: "POST", body: form });
   const blob = await res.blob();
   const link = document.createElement("a");
   link.href = URL.createObjectURL(blob);
   link.download = "review_report.docx";
   link.click();
 };
 const decide = (i, value) => {
   setDecisions((d) => ({ ...d, [i]: value }));
   fetch(`${API}/decision`, {
     method: "POST",
     headers: { "Content-Type": "application/json" },
     body: JSON.stringify({
       reviewer: "reviewer1",
       clause_number: data.findings[i].clause_number,
       decision: value,
     }),
   });
 };
 const toggle = (key) => setActive(active === key ? null : key);
 const passed = data ? data.findings.filter((f) => f.qa_passed).length : 0;
 return (
<div className="app">
<header className="topbar">
<div className="brand">
<div className="logo">⚖</div>
<div>
<div className="title">
             Contract Copilot <span className="tag">AI Contract Review</span>
</div>
<div className="sub">Docling • Template Matching • LangGraph Agents • Word Report</div>
</div>
</div>
<div className="actions">
<label className="upload">
           {file ? file.name : "Upload Contract (.pdf)"}
<input type="file" accept=".pdf" hidden onChange={(e) => setFile(e.target.files[0])} />
</label>
         {data && (
<button className="ghost" onClick={download}>
             Download Word Report
</button>
         )}
<button className="run" onClick={run} disabled={!file || loading}>
           {loading ? "Reviewing..." : "Run Review"}
</button>
</div>
</header>
<div className="subbar">
<div className="steps">
         {AGENTS.map((a) => (
<button
             key={a.key}
             className={
               "step" +
               (data ? " done" : loading ? " busy" : "") +
               (active === a.key ? " active" : "")
             }
             onClick={() => toggle(a.key)}
>
             {a.name}
</button>
         ))}
</div>
</div>
<main className="main">
       {error && <div className="error">{error}</div>}
       {active && (
<AgentPanel
           agent={AGENTS.find((a) => a.key === active)}
           result={data}
           onDownload={download}
         />
       )}
       {!data && (
<section className="hero">
<span className="pill">Approved Template Loaded</span>
<h2>Automated Contract Review &amp; Clause Deviation Check</h2>
<p>
             Upload a contract and the agents will read it, match every clause to the approved
             template, suggest approved wording, check the suggestions and prepare a report.
</p>
<div className="features">
             {FEATURES.map((f) => (
<div className="feature" key={f.title}>
<div className="ficon">{f.icon}</div>
<h4>{f.title}</h4>
<p>{f.text}</p>
</div>
             ))}
</div>
</section>
       )}
       {data && (
<>
<div className="stats">
<button className="stat" onClick={() => toggle("matching")}>
<b>{data.clauses}</b>
<span>Clauses read</span>
</button>
<button className="stat" onClick={() => toggle("generator")}>
<b>{data.findings.length}</b>
<span>Findings</span>
</button>
<button className="stat" onClick={() => toggle("qa")}>
<b>{passed}</b>
<span>QA passed</span>
</button>
<div className="stat">
<b>{data.unusual_total || 0}</b>
<span>Unusual clauses</span>
</div>
<div className="stat">
<b>{Object.keys(decisions).length}</b>
<span>Reviewed</span>
</div>
</div>
<div className="card">
<table>
<thead>
<tr>
<th>Clause</th>
<th>Issue</th>
<th>Suggested wording</th>
<th>Source</th>
<th>QA</th>
<th>Decision</th>
</tr>
</thead>
<tbody>
                 {data.findings.map((f, i) => (
<tr key={i}>
<td><b>{f.clause_number}</b></td>
<td><span className={"badge " + f.issue_type}>{f.issue_type}</span></td>
<td className="wording">{f.suggested_text}</td>
<td>{f.source}</td>
<td>
<span className={"badge " + (f.qa_passed ? "pass" : "check")}>
                         {f.qa_passed ? "Pass" : "Check"}
</span>
</td>
<td>
                       {decisions[i] ? (
<span className={"badge " + decisions[i]}>{decisions[i]}</span>
                       ) : (
<div className="btns">
<button className="approve" onClick={() => decide(i, "Accepted")}>Accept</button>
<button className="reject" onClick={() => decide(i, "Rejected")}>Reject</button>
</div>
                       )}
</td>
</tr>
                 ))}
</tbody>
</table>
</div>
           {data.unusual && data.unusual.length > 0 && (
<div className="card unusual-card">
<h3>Unusual clauses ({data.unusual_total})</h3>
<p className="muted">
                 Clauses with no close match in the approved template. Showing the first {data.unusual.length}.
</p>
<table>
<thead>
<tr>
<th>Clause</th>
<th>Flag</th>
<th>Contract wording</th>
<th>Note</th>
</tr>
</thead>
<tbody>
                   {data.unusual.map((u, i) => (
<tr key={i}>
<td><b>{u.clause_number}</b></td>
<td><span className="badge unusual">unusual</span></td>
<td className="wording">{u.original_text}</td>
<td>{u.explanation}</td>
</tr>
                   ))}
</tbody>
</table>
</div>
           )}
</>
       )}
</main>
</div>
 );
}