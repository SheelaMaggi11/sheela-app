import { StrictMode, useState } from "react";
import { createRoot } from "react-dom/client";
import "./index.css";
import App from "./App.jsx";
import Obligations from "./Obligations.jsx";
function Shell() {
 const [tab, setTab] = useState("copilot");
 return (
<>
<nav className="tabs">
<button className={tab === "copilot" ? "tab on" : "tab"} onClick={() => setTab("copilot")}>
         Contract Copilot
</button>
<button className={tab === "obligations" ? "tab on" : "tab"} onClick={() => setTab("obligations")}>
         Obligation Monitor
</button>
</nav>
<div style={{ display: tab === "copilot" ? "block" : "none" }}>
<App />
</div>
<div style={{ display: tab === "obligations" ? "block" : "none" }}>
<Obligations />
</div>
</>
 );
}
createRoot(document.getElementById("root")).render(
<StrictMode>
<Shell />
</StrictMode>
);