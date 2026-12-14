from apscheduler.schedulers.background import BackgroundScheduler
from agents.monitor import run_check
_scheduler = None

def start_scheduler():
   global _scheduler
   if _scheduler is not None:
       return
   _scheduler = BackgroundScheduler()
   _scheduler.add_job(run_check, "cron", hour=9, minute=0)
   _scheduler.start()