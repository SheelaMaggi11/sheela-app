import uuid
from datetime import date, datetime, timezone
from backend.app.db import get_client
TABLE = "obligations"
def load():
   rows = get_client().table(TABLE).select("data").order("id").execute().data
   return [r["data"] for r in rows]

def add_extracted(obligations, source):
    client = get_client()
    client.table(TABLE).delete().eq("source", source).execute()
    rows = []
    for o in obligations:
        item = {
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
        rows.append({"id": item["id"], "source": source, "data": item})

    if rows:
        client.table(TABLE).insert(rows).execute()
    return load()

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
    client = get_client()
    found = client.table(TABLE).select("data").eq("id", item_id).execute().data

    if not found:
        return None
    item = found[0]["data"]
    item.update({k: v for k, v in fields.items() if v is not None})

    client.table(TABLE).update(
        {"data": item, "updated_at": datetime.now(timezone.utc).isoformat()}
    ).eq("id", item_id).execute()
    return item

def summary(source=None):
    counts = {"completed": 0, "upcoming": 0, "overdue": 0, "unscheduled": 0}
    for i in load():
        if source and i["source"] != source:
            continue
        counts[state(i)] += 1
    return counts

def save(items):
   client = get_client()
   for item in items:
       client.table(TABLE).update(
           {"data": item, "updated_at": datetime.now(timezone.utc).isoformat()}
       ).eq("id", item["id"]).execute()
 