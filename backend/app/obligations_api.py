import os
import shutil
from typing import Optional
from fastapi import APIRouter, File, UploadFile
from pydantic import BaseModel
from agents.ingestion import read_document
from agents.matching import split_clauses
from agents.obligation import extract_obligations
from agents import register
from agents.monitor import run_check, LOG
router = APIRouter(prefix="/obligations")

class Confirm(BaseModel):
   owner: str
   due_date: Optional[str] = None

@router.post("/extract")
async def extract(file: UploadFile = File(...)):
   os.makedirs("data/uploads", exist_ok=True)
   path = f"data/uploads/{file.filename}"
   with open(path, "wb") as f:
       shutil.copyfileobj(file.file, f)
   found = extract_obligations(split_clauses(read_document(path)))
   register.add_extracted(found, file.filename)
   return {"count": len(found), "source":file.filename}

@router.get("")
def list_all(source: Optional[str] = None):
   return [register.view(i) for i in register.load() if not source or i["source"] == source]

@router.get("/summary")
def summary(source: Optional[str] = None):
   return register.summary(source)

@router.post("/{item_id}/confirm")
def confirm(item_id: str, body: Confirm):
   item = register.update(item_id, owner=body.owner, due_date=body.due_date, confirmed=True)
   return register.view(item) if item else {"error": "not found"}

@router.post("/{item_id}/complete")
def complete(item_id: str):
   item = register.update(item_id, completed=True)
   return register.view(item) if item else {"error": "not found"}

@router.post("/check")
def check_now():
   return {"sent": run_check()}

@router.get("/reminders")
def reminders():
   if not os.path.exists(LOG):
       return []
   with open(LOG, encoding="utf-8") as f:
       return f.read().splitlines()[-20:]