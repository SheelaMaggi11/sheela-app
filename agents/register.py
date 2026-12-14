import json
import os
import uuid
from datetime import date, datetime
PATH = "data/obligations.json"

def load():
   if not os.path.exists(PATH):
       return []
   with open(PATH, encoding="utf-8") as f:
       return json.load(f)

def save(items):
   os.makedirs("data", exist_ok=True)
   with open(PATH, "w", encoding="utf-8") as f:
       json.dump(items, f, indent=2)

def add_extracted(obligations, source):
   items = [i for i in load() if i["source"] != source]
   for o in obligations:
       items.append(
           {
               "id": uuid.uuid4().hex[:8],
               "source": source,
               "party": o.party,
               "action": o.action,
               "due_phrase": o.due_date,
               "due_date": None,
               "evidence": o.evidence,
               "owner": None,
               "confirmed": False,
               "completed": False,
           }
       )
   save(items)
   return items

def state(item):
   if item["completed"]:
       return "completed"
   if not item["due_date"]:
       return "unscheduled"
   due = datetime.strptime(item["due_date"], "%Y-%m-%d").date()
   return "overdue" if due < date.today() else "upcoming"

def view(item):
   return {**item, "state": state(item)}

def update(item_id, **fields):
   items = load()
   for i in items:
       if i["id"] == item_id:
           i.update({k: v for k, v in fields.items() if v is not None})
           save(items)
           return i
   return None

def summary(source=None):
   counts = {"completed": 0, "upcoming": 0, "overdue": 0, "unscheduled": 0}
   for i in load():
       if source and i["source"] != source:
           continue
       counts[state(i)] += 1
   return counts