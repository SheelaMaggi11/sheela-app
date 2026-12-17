import os
import smtplib
from datetime import date, datetime
from email.message import EmailMessage
from dotenv import load_dotenv
from agents import register
load_dotenv()
LOG = "data/reminders.log"
WARN_DAYS = (7, 1, 0)
MAX_REMINDERS = 3

def send_email(subject, body):
   user = os.getenv("GMAIL_USER")
   password = os.getenv("GMAIL_APP_PASSWORD")
   to = os.getenv("ALERT_EMAIL")
   if not (user and password and to):
       return "missing .env values"
   try:
       msg = EmailMessage()
       msg["Subject"] = subject
       msg["From"] = user
       msg["To"] = to
       msg.set_content(body)
       with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as s:
           s.starttls()
           s.login(user, password)
           s.send_message(msg)
       return True
   except Exception as e:
       return f"{type(e).__name__}: {e}"

def write_log(line):
   os.makedirs("data", exist_ok=True)
   with open(LOG, "a", encoding="utf-8") as f:
       f.write(line + "\n")

def notify(item, kind, message):
   emailed = send_email(f"[{kind}] Contract obligation", message)
   stamp = datetime.now().isoformat(timespec="seconds")
   write_log(
       f"{stamp} | {kind} | {item['id']} | owner={item['owner']} | emailed={emailed} | {message}"
   )

def run_check():
   items = register.load()
   today = date.today()
   sent = []
   for item in items:
       if item["completed"] or not item["confirmed"] or not item["due_date"]:
           continue
       if item.get("last_reminder") == today.isoformat():
           continue
       if item.get("reminders_sent", 0) >= MAX_REMINDERS:
           continue
       due = datetime.strptime(item["due_date"], "%Y-%m-%d").date()
       days = (due - today).days
       duty = f"{item['party']} shall {item['action']}"
       kind = None
       if days < 0:
           kind = "ESCALATION"
           message = f"OVERDUE by {-days} day(s): {duty} (owner {item['owner']}, due {item['due_date']})"
       elif days in WARN_DAYS:
           kind = "REMINDER"
           message = f"Due in {days} day(s): {duty} (owner {item['owner']}, due {item['due_date']})"
       if kind:
           notify(item, kind, message)
           item["reminders_sent"] = item.get("reminders_sent", 0) + 1
           item["last_reminder"] = today.isoformat()
           sent.append({"id": item["id"], "kind": kind})
   register.save(items)
   return sent