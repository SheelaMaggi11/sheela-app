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
app = FastAPI()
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
   result = run_pipeline(save_upload(file))
   return {"clauses": len(result["clauses"]), "findings": result["findings"]}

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