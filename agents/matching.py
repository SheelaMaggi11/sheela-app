import re
from difflib import SequenceMatcher
from backend.app.models import Clause, Finding

def split_clauses(text):
   parts = re.split(r"\n(?=\d+(?:\.\d+)*[.)]?\s)", text)
   clauses = []
   for part in parts:
       match = re.match(r"(\d+(?:\.\d+)*)[.)]?\s+(.*)", part.strip(), re.S)
       if match:
           clauses.append(Clause(number=match.group(1), text=match.group(2).strip()))
   return clauses

def load_template(path):
   with open(path, encoding="utf-8") as f:
       return split_clauses(f.read())

def similarity(a, b):
   return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def match_clauses(contract, template):
   findings = []
   for t in template:
       best, score = None, 0
       for c in contract:
           s = similarity(t.text, c.text)
           if s > score:
               best, score = c, s
       if best is None or score < 0.3:
           findings.append(Finding(
               clause_number=t.number,
               issue_type="missing",
               suggested_text=t.text,
               source=f"Template clause {t.number}",
           ))
       elif score < 0.85:
           findings.append(Finding(
               clause_number=best.number,
               issue_type="different",
               suggested_text=t.text,
               source=f"Template clause {t.number}",
               original_text=best.text,
           ))
   return findings
   
def find_unusual(contract, template, findings, threshold=0.35, min_words=10):
   matched = {f.clause_number for f in findings if f.issue_type == "different"}
   unusual = []
   for c in contract:
       if c.number in matched or len(c.text.split()) < min_words:
           continue
       best = max((similarity(c.text, t.text) for t in template), default=0)
       if best < threshold:
           unusual.append(Finding(
               clause_number=c.number,
               issue_type="unusual",
               source="No close template clause",
               original_text=c.text,
               explanation=f"Closest template similarity {best:.2f}",
           ))
   return unusual