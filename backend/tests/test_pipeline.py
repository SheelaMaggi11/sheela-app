from agents.ingestion import read_document
from agents.matching import split_clauses

def test_read_document():
   assert len(read_document("data/sample.pdf")) > 100

def test_split_clauses():
   assert len(split_clauses(read_document("data/sample.pdf"))) > 10