from backend.app.llm import ask_groq

def generate_suggestions(findings, contract):
   by_number = {c.number: c.text for c in contract}
   llm_up = True
   for f in findings:
       if f.issue_type == "missing":
           f.explanation = f"Approved clause is missing ({f.source})."
           continue
       f.explanation = f"Contract wording differs from {f.source}."
       if not llm_up:
           continue
       prompt = (
           f"Contract clause:\n{by_number.get(f.clause_number, '')}\n\n"
           f"Approved clause:\n{f.suggested_text}\n\n"
           "In one sentence, explain how the contract clause differs from the approved clause."
       )
       reply = ask_groq(prompt)
       if reply.startswith("LLM_UNAVAILABLE"):
           llm_up = False
       else:
           f.explanation = reply
   return findings