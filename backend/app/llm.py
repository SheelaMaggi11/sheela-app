from groq import Groq
from .config import settings
client = Groq(api_key=settings.groq_api_key, timeout=20, max_retries=1)

def ask_groq(prompt):
   try:
       response = client.chat.completions.create(
           model="llama-3.3-70b-versatile",
           messages=[{"role": "user", "content": prompt}],
       )
       return response.choices[0].message.content
   except Exception as e:
       return f"LLM_UNAVAILABLE: {type(e).__name__}"