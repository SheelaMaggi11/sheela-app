import re
from backend.app.models import Obligation
TIMING = re.compile(
   r"(within\s+[\w\s()-]{1,30}?\s+(?:days?|months?|years?)[^.;,]{0,40}"
   r"|no later than[^.;,]{3,50}"
   r"|by\s+\d{1,2}\s+\w+\s+\d{4}"
   r"|(?:each|every)\s+(?:quarter|month|year|week)"
   r"|annually|quarterly|monthly|weekly)",
   re.I,
)

def extract_obligations(clauses):
   found = []
   for c in clauses:
       for sentence in re.split(r"(?<=[.;])\s+|\n", c.text):
           sentence = sentence.strip()
           m = re.match(r"^(.{3,60}?)\s+(shall|must|will)\s+(.+)$", sentence, re.I)
           if not m:
               continue
           t = TIMING.search(sentence)
           found.append(
               Obligation(
                   party=m.group(1).strip(),
                   action=m.group(3).strip().rstrip("."),
                   due_date=t.group(0).strip() if t else None,
                   evidence=f"Clause {c.number}: {sentence}",
               )
           )
   return found