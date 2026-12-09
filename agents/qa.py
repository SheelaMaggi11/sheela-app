def check_findings(findings, template):
   approved = {t.number: t.text.strip() for t in template}
   for f in findings:
       ok = bool(f.suggested_text) and bool(f.source)
       if ok:
           number = f.source.replace("Template clause ", "")
           ok = approved.get(number) == f.suggested_text.strip()
       f.qa_passed = ok
   return findings