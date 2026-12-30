import hmac, re
from database import query, hash_password

def verify(password, stored):
    salt = bytes.fromhex(stored.split(":")[0])
    return hmac.compare_digest(hash_password(password, salt), stored)

def login(email, password):
    rows = query("SELECT id,name,password FROM users WHERE email=?", (email.lower(),))
    return rows[0][:2] if rows and verify(password, rows[0][2]) else None

def admin_login(username, password):
    rows = query("SELECT password FROM admin WHERE username=?", (username,))
    return bool(rows) and verify(password, rows[0][0])

def register(name, email, phone, password):
    if not name: raise ValueError("Enter your name.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.\w+", email): raise ValueError("Enter a valid email.")
    if not re.fullmatch(r"\d{10}", phone): raise ValueError("Phone must have 10 digits.")
    if len(password) < 6: raise ValueError("Password needs at least 6 characters.")
    if query("SELECT 1 FROM users WHERE email=?", (email.lower(),)): raise ValueError("Email already registered.")
    query("INSERT INTO users(name,email,phone,password) VALUES(?,?,?,?)", (name, email.lower(), phone, hash_password(password)))
