import os
import shutil
from fastapi import FastAPI, UploadFile, File
from .agents.ingestion import read_document
from .agents.matching import split_clauses, load_template, match_clauses
app = FastAPI()

@app.get("/")
def home():
   return {"status": "ok"}

@app.post("/review")
async def review(file: UploadFile = File(...)):
   os.makedirs("data/uploads", exist_ok=True)
   path = f"data/uploads/{file.filename}"
   with open(path, "wb") as f:
       shutil.copyfileobj(file.file, f)
   clauses = split_clauses(read_document(path))
   template = load_template("data/template.txt")
   findings = match_clauses(clauses, template)
   return {"clauses": len(clauses), "findings": findings}