import os
from dotenv import load_dotenv
load_dotenv()

class Settings:
   groq_api_key = os.getenv("GROQ_API_KEY")
   gemini_api_key = os.getenv("GEMINI_API_KEY")
   supabase_url = os.getenv("SUPABASE_URL")
   supabase_anon_key = os.getenv("SUPABASE_ANON_KEY")
   supabase_service_key = os.getenv("SUPABASE_SERVICE_KEY")

settings = Settings()