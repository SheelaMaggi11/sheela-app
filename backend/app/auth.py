USERS = {"reviewer": "reviewer123"}

def verify_login(username, password):
   return USERS.get(username) == password