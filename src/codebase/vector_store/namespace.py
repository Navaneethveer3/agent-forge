import re

def get_user_namespace(username : str, user_id : str):
    username_slug = re.sub(r"[^a-zA-Z0-9-]", "-", username.strip().lower()).strip("-")

    if not username_slug:
        raise ValueError("Invalid username.")
    
    if not user_id or not re.fullmatch(r"[a-zA-Z0-9-]+", user_id):
        raise ValueError("Invalid user ID.")
    
    return f"{username_slug}-{user_id}"