import json
import os
import shutil
from datetime import date, datetime
from typing import Optional
from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel
from agents.ingestion import read_document
from agents.matching import split_clauses
from agents.obligation import extract_obligations
from agents import register
from agents.monitor import run_check, LOG
from backend.app.db import get_client
router = APIRouter(prefix="/obligations")
AUDIT = "data/obligation_audit.jsonl"

class Confirm(BaseModel):
   owner: str
   due_date: Optional[str] = None
   by: str = "reviewer1"

def find(item_id):
   for item in register.load():
       if str(item["id"]) == item_id:
           return item
   raise HTTPException(404, "Obligation not found")

def record(action, item, by):
   try:
       get_client().table("obligation_audit").insert(
           {
               "action": action,
               "by_user": by,
               "obligation_id": item["id"],
               "source": item["source"],
               "owner": item.get("owner"),
               "due_date": item.get("due_date"),
           }
       ).execute()
   except Exception:
       pass

@router.post("/extract")
async def extract(file: UploadFile = File(...)):
   os.makedirs("data/uploads", exist_ok=True)
   path = f"data/uploads/{file.filename}"
   with open(path, "wb") as f:
       shutil.copyfileobj(file.file, f)
   found = extract_obligations(split_clauses(read_document(path)))
   register.add_extracted(found, file.filename)
   return {"count": len(found), "source": file.filename}

@router.get("")
def list_all(source: Optional[str] = None):
   return [register.view(i) for i in register.load() if not source or i["source"] == source]

@router.get("/summary")
def summary(source: Optional[str] = None):
   return register.summary(source)

@router.post("/{item_id}/confirm")
def confirm(item_id: str, body: Confirm):
   find(item_id)
   owner = body.owner.strip()
   if not owner:
       raise HTTPException(400, "Owner name is required")
   try:
       due = date.fromisoformat(body.due_date or "").isoformat()
   except ValueError:
       raise HTTPException(400, "A valid due date is required")
   item = register.update(item_id, owner=owner, due_date=due, confirmed=True)
   record("confirm", item, body.by)
   return register.view(item)

@router.post("/{item_id}/complete")
def complete(item_id: str, by: str = "reviewer1"):
   if not find(item_id).get("confirmed"):
       raise HTTPException(400, "Confirm the owner and due date first")
   item = register.update(item_id, completed=True)
   record("complete", item, by)
   return register.view(item)

@router.post("/check")
def check_now():
   return {"sent": run_check()}

@router.get("/reminders")
def reminders():
   if not os.path.exists(LOG):
       return []
   with open(LOG, encoding="utf-8") as f:
       return f.read().splitlines()[-20:]