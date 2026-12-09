import { useState } from "react";

import "./App.css";

const API = "http://127.0.0.1:8000";

const STEPS = ["Ingestion", "Matching", "Generator", "QA", "Writer"];

const FEATURES = [

  { icon: "⇄", title: "Template Matching", text: "Every contract clause is compared with the approved template to find missing or changed wording." },

  { icon: "✓", title: "QA-Checked Suggestions", text: "Each suggested fix is traced to its source clause and verified before review." },

  { icon: "🛡", title: "Reviewer Sign-off", text: "Accept or reject every finding, then download the Word report." },

];

export default function App() {

  const [file, setFile] = useState(null);

  const [data, setData] = useState(null);

  const [decisions, setDecisions] = useState({});

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState("");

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

          {STEPS.map((s) => (
<span key={s} className={"step" + (data ? " done" : loading ? " busy" : "")}>

              {s}
</span>

          ))}
</div>
</div>
<main className="main">

        {error && <div className="error">{error}</div>}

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
<div className="stat"><b>{data.clauses}</b><span>Clauses read</span></div>
<div className="stat"><b>{data.findings.length}</b><span>Findings</span></div>
<div className="stat"><b>{passed}</b><span>QA passed</span></div>
<div className="stat"><b>{Object.keys(decisions).length}</b><span>Reviewed</span></div>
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
<td><span className={"badge " + (f.qa_passed ? "pass" : "check")}>{f.qa_passed ? "Pass" : "Check"}</span></td>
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
</>

        )}
</main>
</div>

  );

}
 