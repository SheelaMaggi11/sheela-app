import json
from datetime import datetime, timezone
from pydantic import BaseModel
from .db import log_decision
import os
import shutil
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from .graph import run_pipeline
from .obligations_api import router as obligations_router
app = FastAPI()
app.include_router(obligations_router)
app.add_middleware(
   CORSMiddleware,
   allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
   allow_methods=["*"],
   allow_headers=["*"],
)

def save_upload(file):
   os.makedirs("data/uploads", exist_ok=True)
   path = f"data/uploads/{file.filename}"
   with open(path, "wb") as f:
       shutil.copyfileobj(file.file, f)
   return path

@app.get("/")
def home():
   return {"status": "ok"}

@app.post("/review")
async def review(file: UploadFile = File(...)):
   r = run_pipeline(save_upload(file))
   findings = r["findings"]
   passed = sum(1 for f in findings if f.qa_passed)
   return {
       "clauses": len(r["clauses"]),
       "findings": findings,
       "unusual_total": len(r["unusual"]),
       "unusual": r["unusual"][:25],
       "agents": {
           "ingestion": {
               "characters": len(r["text"]),
               "words": len(r["text"].split()),
               "preview": r["text"][:1500],
           },
           "matching": {
               "clauses": len(r["clauses"]),
               "template_clauses": len(r["template"]),
               "findings": len(findings),
               "clause_list": [
                   {"number": c.number, "text": c.text[:120]} for c in r["clauses"][:20]
               ],
           },
           "generator": {
               "explanations": [
                   {"clause": f.clause_number, "text": f.explanation} for f in findings
               ]
           },
           "qa": {
               "passed": passed,
               "total": len(findings),
               "checks": [
                   {"clause": f.clause_number, "passed": bool(f.qa_passed)} for f in findings
               ],
           },
           "writer": {"report": os.path.basename(r["report"]), "rows": len(findings)},
       },
   }

@app.post("/report")
async def report(file: UploadFile = File(...)):
   result = run_pipeline(save_upload(file))
   return FileResponse(result["report"], filename="review_report.docx")

class Decision(BaseModel):
   reviewer: str
   clause_number: str
   decision: str

@app.post("/decision")
def decision(d: Decision):
   os.makedirs("data", exist_ok=True)
   record = {
       "time": datetime.now(timezone.utc).isoformat(),
       "reviewer": d.reviewer,
       "clause_number": d.clause_number,
       "decision": d.decision,
   }
   with open("data/audit_log.jsonl", "a", encoding="utf-8") as f:
       f.write(json.dumps(record) + "\n")
   saved = log_decision(d.reviewer, d.clause_number, d.decision)
   return {"saved_local": True, "saved_supabase": saved}