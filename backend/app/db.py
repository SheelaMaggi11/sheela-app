from supabase import create_client
from .config import settings

def get_client():
   return create_client(settings.supabase_url, settings.supabase_service_key)

def log_decision(reviewer, clause_number, decision):
   try:
       get_client().table("audit_log").insert(
           {"reviewer": reviewer, "clause_number": clause_number, "decision": decision}
       ).execute()
       return True
   except Exception:
       return False