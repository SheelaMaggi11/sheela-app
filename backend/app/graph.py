from typing import Any, List, TypedDict
from langgraph.graph import END, StateGraph
from agents.ingestion import read_document
from agents.matching import split_clauses, load_template, match_clauses, find_unusual
from agents.generator import generate_suggestions
from agents.qa import check_findings
from agents.writer import write_report

class State(TypedDict, total=False):
   path: str
   text: str
   clauses: List[Any]
   template: List[Any]
   findings: List[Any]
   unusual: List[Any]
   report: str

def ingest(s):
   return {"text": read_document(s["path"])}

def match(s):
   clauses = split_clauses(s["text"])
   template = load_template("data/template.txt")
   findings = match_clauses(clauses, template)
   return {
       "clauses": clauses,
       "template": template,
       "findings": findings,
       "unusual": find_unusual(clauses, template, findings),
   }

def generate(s):
   return {"findings": generate_suggestions(s["findings"], s["clauses"])}

def qa(s):
   return {"findings": check_findings(s["findings"], s["template"])}

def write(s):
   return {"report": write_report(s["findings"], "data/report.docx")}

graph = StateGraph(State)
graph.add_node("ingest", ingest)
graph.add_node("match", match)
graph.add_node("generate", generate)
graph.add_node("qa", qa)
graph.add_node("write", write)
graph.set_entry_point("ingest")
graph.add_edge("ingest", "match")
graph.add_edge("match", "generate")
graph.add_edge("generate", "qa")
graph.add_edge("qa", "write")
graph.add_edge("write", END)
pipeline = graph.compile()

def run_pipeline(path):
   return pipeline.invoke({"path": path})