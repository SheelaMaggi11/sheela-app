import difflib
from datetime import datetime, timezone
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
AUTHOR = "Contract Copilot"
counter = [0]

def stamp(el):
   counter[0] += 1
   el.set(qn("w:id"), str(counter[0]))
   el.set(qn("w:author"), AUTHOR)
   el.set(qn("w:date"), datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))

def make_run(text, deleted=False):
   run = OxmlElement("w:r")
   node = OxmlElement("w:delText" if deleted else "w:t")
   node.set(qn("xml:space"), "preserve")
   node.text = text
   run.append(node)
   return run

def add_tracked(paragraph, kind, text):
   el = OxmlElement("w:" + kind)
   stamp(el)
   el.append(make_run(text, deleted=(kind == "del")))
   paragraph._p.append(el)

def tracked_paragraph(doc, old, new):
   p = doc.add_paragraph()
   a, b = old.split(), new.split()
   for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b).get_opcodes():
       if op == "equal":
           p.add_run(" ".join(a[i1:i2]) + " ")
           continue
       if i2 > i1:
           add_tracked(p, "del", " ".join(a[i1:i2]) + " ")
       if j2 > j1:
           add_tracked(p, "ins", " ".join(b[j1:j2]) + " ")
   return p

def write_report(findings, path):
   doc = Document()
   doc.add_heading("Contract Review Findings", level=1)
   table = doc.add_table(rows=1, cols=4)
   table.style = "Table Grid"
   for i, name in enumerate(["Clause", "Issue", "Suggested wording", "Source"]):
       table.rows[0].cells[i].text = name
   for f in findings:
       row = table.add_row().cells
       row[0].text = f.clause_number
       row[1].text = f.issue_type
       row[2].text = (f.suggested_text or "").replace("\n", " - ")
       row[3].text = f.source or ""
   doc.add_page_break()
   doc.add_heading("Proposed edits (Track Changes)", level=1)
   for f in findings:
       doc.add_heading(f"Clause {f.clause_number} - {f.issue_type}", level=2)
       tracked_paragraph(doc, f.original_text or "", f.suggested_text or "")
   doc.save(path)
   return path