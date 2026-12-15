import { useEffect, useState } from "react";
const API = "http://127.0.0.1:8000";
export default function Obligations() {
 const [file, setFile] = useState(null);
 const [source, setSource] = useState(null);
 const [items, setItems] = useState([]);
 const [summary, setSummary] = useState(null);
 const [reminders, setReminders] = useState([]);
 const [drafts, setDrafts] = useState({});
 const [busy, setBusy] = useState(false);
 const [checking, setChecking] = useState(false);
 const [note, setNote] = useState("");
 const [error, setError] = useState("");
 const [checkResult, setCheckResult] = useState(null);
 const loadReminders = async () => {
   try {
     setReminders(await fetch(`${API}/obligations/reminders`).then((r) => r.json()));
   } catch {
     setError("Cannot reach the server");
   }
 };
 const loadResults = async (src) => {
   if (!src) return;
   const q = `?source=${encodeURIComponent(src)}`;
   const [a, b] = await Promise.all([
     fetch(`${API}/obligations${q}`).then((r) => r.json()),
     fetch(`${API}/obligations/summary${q}`).then((r) => r.json()),
   ]);
   setItems(a);
   setSummary(b);
 };
 useEffect(() => {
   loadReminders();
 }, []);
 useEffect(() => {
   if (error) window.scrollTo({ top: 0, behavior: "smooth" });
 }, [error]);
 const extract = async () => {
   if (!file) return;
   setBusy(true);
   setError("");
   setNote("");
   setCheckResult(null);
   setDrafts({});
   const form = new FormData();
   form.append("file", file);
   try {
     const res = await fetch(`${API}/obligations/extract`, { method: "POST", body: form });
     if (!res.ok) throw new Error("Server error " + res.status);
     const body = await res.json();
     setSource(body.source);
     await loadResults(body.source);
     setNote(`${body.count} obligations found in ${body.source}`);
   } catch (e) {
     setError(e.message);
   }
   setBusy(false);
 };
 const runCheck = async () => {
   setChecking(true);
   setError("");
   setNote("");
   setCheckResult(null);
   try {
     const res = await fetch(`${API}/obligations/check`, { method: "POST" });
     const body = await res.json();
     if (!res.ok) throw new Error(body.detail || "Daily check failed");
     setCheckResult({
       time: new Date().toLocaleString(),
       sent: Array.isArray(body.sent) ? body.sent : [],
     });
     await loadReminders();
     if (source) await loadResults(source);
   } catch (e) {
     setError(e.message || "Cannot run daily check");
   } finally {
     setChecking(false);
   }
 };
 const setDraft = (id, field, value) =>
   setDrafts((d) => ({ ...d, [id]: { ...d[id], [field]: value } }));
 const send = async (url, options) => {
   setError("");
   setNote("");
   try {
     const res = await fetch(url, options);
     const body = await res.json();
     if (!res.ok) throw new Error(body.detail || "Request failed");
     await loadResults(source);
     return true;
   } catch (e) {
     setError(e.message);
     return false;
   }
 };
 const confirm = async (item) => {
   const d = drafts[item.id] || {};
   const owner = (d.owner ?? item.owner ?? "").trim();
   const due = d.due ?? item.due_date ?? "";
   if (!owner) {
     setError("Enter an owner first");
     return;
   }
   if (!due) {
     setError("Choose a due date first");
     return;
   }
   const ok = await send(`${API}/obligations/${item.id}/confirm`, {
     method: "POST",
     headers: { "Content-Type": "application/json" },
     body: JSON.stringify({ owner, due_date: due }),
   });
   if (ok) setNote("Owner and due date confirmed");
 };
 const complete = async (item) => {
   const ok = await send(`${API}/obligations/${item.id}/complete`, { method: "POST" });
   if (ok) setNote("Marked as completed");
 };
 return (
<div>
<header className="topbar">
<div className="brand">
<div className="logo">📋</div>
<div>
<div className="title">
             Obligation Monitor <span className="tag">Post-signing tracking</span>
</div>
<div className="sub">Extract duties • Confirm owner and due date • Track overdue</div>
</div>
</div>
<div className="actions">
<label className="upload">
           {file ? file.name : "Upload signed contract (.pdf)"}
<input type="file" accept=".pdf" hidden onChange={(e) => setFile(e.target.files[0])} />
</label>
<button className="run" onClick={extract} disabled={!file || busy}>
           {busy ? "Extracting..." : "Extract obligations"}
</button>
<button className="ghost" onClick={runCheck} disabled={checking}>
           {checking ? "Checking..." : "Run daily check"}
</button>
</div>
</header>
<main className="main">
       {error && <div className="error">{error}</div>}
       {note && <div className="hint" style={{ marginBottom: 16 }}>{note}</div>}
       {checkResult && (
<div className="panel" style={{ marginBottom: 16 }}>
<h3>Daily check results</h3>
<p className="muted">Run at {checkResult.time}</p>
           {checkResult.sent.length === 0 ? (
<p className="hint">No new reminders due.</p>
           ) : (
<pre style={{ whiteSpace: "pre-wrap" }}>
               {checkResult.sent
                 .map((s) => {
 const it = items.find((i) => String(i.id) === String(s.id));
 return it
   ? `${s.kind}: ${it.party} shall ${it.action} (Owner: ${it.owner}, Due: ${it.due_date})`
   : `${s.kind}: item ${s.id}`;
})
                 .join("\n")}
</pre>
           )}
<button className="reject" onClick={() => setCheckResult(null)}>Close</button>
</div>
       )}
       {!source && (
<section className="hero">
<span className="pill">Obligation Monitor</span>
<h2>Turn contract duties into tracked work</h2>
<p>
             Upload a signed contract and click Extract obligations. The duties found in that
             contract appear here, ready for an owner and a due date.
</p>
</section>
       )}
       {source && summary && (
<>
<p className="muted">Showing obligations from <b>{source}</b></p>
<div className="stats">
<div className="stat"><b>{summary.completed}</b><span>Completed</span></div>
<div className="stat"><b>{summary.upcoming}</b><span>Upcoming</span></div>
<div className="stat"><b>{summary.overdue}</b><span>Overdue</span></div>
<div className="stat"><b>{summary.unscheduled}</b><span>Needs due date</span></div>
</div>
<div className="card">
<table>
<thead>
<tr>
<th>Duty</th>
<th>Timing in contract</th>
<th>Owner</th>
<th>Due date</th>
<th>Status</th>
<th>Action</th>
</tr>
</thead>
<tbody>
                 {items.length === 0 && (
<tr>
<td colSpan="6">No obligations were found in this contract.</td>
</tr>
                 )}
                 {items.map((it) => (
<tr key={it.id}>
<td className="wording">
<b>{it.party}</b> shall {it.action}
<div className="muted">{it.evidence}</div>
</td>
<td>{it.due_phrase || "-"}</td>
<td>
<input
                         className="cell-input"
                         placeholder="Owner name"
                         defaultValue={it.owner || ""}
                         onChange={(e) => setDraft(it.id, "owner", e.target.value)}
                       />
</td>
<td>
<input
                         className="cell-input"
                         type="date"
                         defaultValue={it.due_date || ""}
                         onChange={(e) => setDraft(it.id, "due", e.target.value)}
                       />
</td>
<td><span className={"badge " + it.state}>{it.state}</span></td>
<td>
<div className="btns">
<button className="approve" onClick={() => confirm(it)}>Confirm</button>
                         {!it.completed && (
<button className="reject" onClick={() => complete(it)}>Complete</button>
                         )}
</div>
</td>
</tr>
                 ))}
</tbody>
</table>
</div>
</>
       )}
<div className="panel">
<h3>Reminders and escalations</h3>
<p className="muted">
           Sent by the daily check, which runs every day at 9:00. Each duty gets at most one reminder per day.
</p>
         {reminders.length === 0 ? (
<p className="hint">No reminders yet. Confirm a duty with an owner and a due date, then click Run daily check.</p>
         ) : (
<pre>{reminders.join("\n")}</pre>
         )}
</div>
</main>
</div>
 );
}
