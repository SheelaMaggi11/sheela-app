import os
from .db import get_client

def upload_contract(path):
   name = os.path.basename(path)
   try:
       with open(path, "rb") as f:
           get_client().storage.from_("contracts").upload(
               name, f.read(), {"upsert": "true"}
           )
       return name
   except Exception:
       return None