import os
import shutil
from typing import Optional
from fastapi import APIRouter, File, UploadFile
from pydantic import BaseModel
from agents.ingestion import read_document
from agents.matching import split_clauses
from agents.obligation import extract_obligations
from agents import register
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
   return {"count": len(found)}

@router.get("")
def list_all():
   return [register.view(i) for i in register.load()]

@router.get("/summary")
def summary():
   return register.summary()

@router.post("/{item_id}/confirm")
def confirm(item_id: str, body: Confirm):
   item = register.update(item_id, owner=body.owner, due_date=body.due_date, confirmed=True)
   return register.view(item) if item else {"error": "not found"}

@router.post("/{item_id}/complete")
def complete(item_id: str):
   item = register.update(item_id, completed=True)
   return register.view(item) if item else {"error": "not found"}