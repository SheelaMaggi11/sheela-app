from typing import Optional
from pydantic import BaseModel

class Clause(BaseModel):
   number: str
   text: str

class Finding(BaseModel):
   clause_number: str
   issue_type: str
   suggested_text: Optional[str] = None
   source: Optional[str] = None
   original_text: Optional[str] = None
   explanation: Optional[str] = None
   qa_passed: Optional[bool] = None
   status: str = "pending"

class Obligation(BaseModel):
   party: str
   action: str
   due_date: Optional[str] = None
   evidence: Optional[str] = None