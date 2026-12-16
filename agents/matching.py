import re
from difflib import SequenceMatcher
from backend.app.models import Clause, Finding
STOP = {
   "the", "and", "shall", "this", "that", "with", "for", "any", "all",
   "are", "from", "such", "other", "which", "its", "has", "have", "will",
   "must", "may", "not", "each", "party", "agreement",
}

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

def keywords(text):
   return {w for w in re.findall(r"[a-z]+", text.lower()) if len(w) > 2 and w not in STOP}

def topic_score(a, b):
   wa, wb = keywords(a), keywords(b)
   if not wa or not wb:
       return 0.0
   overlap = len(wa & wb) / min(len(wa), len(wb))
   return 0.6 * overlap + 0.4 * similarity(a, b)

def match_clauses(contract, template):
   contract = [c for c in contract if len(c.text.split()) >= 6]
   pairs = sorted(
       (
           (topic_score(t.text, c.text), ti, ci)
           for ti, t in enumerate(template)
           for ci, c in enumerate(contract)
       ),
       reverse=True,
   )
   chosen = {}
   used = set()
   for score, ti, ci in pairs:
       if score < 0.35:
           break
       if ti in chosen or ci in used:
           continue
       chosen[ti] = ci
       used.add(ci)
   findings = []
   for ti, t in enumerate(template):
       if ti not in chosen:
           findings.append(Finding(
               clause_number=t.number,
               issue_type="missing",
               suggested_text=t.text,
               source=f"Template clause {t.number}",
           ))
           continue
       c = contract[chosen[ti]]
       if similarity(t.text, c.text) < 0.85:
           findings.append(Finding(
               clause_number=c.number,
               issue_type="different",
               suggested_text=t.text,
               source=f"Template clause {t.number}",
               original_text=c.text,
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