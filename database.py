"""SQLite schema, sample data and helper functions."""
import os, sqlite3, hashlib

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "bus.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, phone TEXT, password TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS admin(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS buses(id INTEGER PRIMARY KEY, number TEXT UNIQUE NOT NULL, name TEXT NOT NULL, seats INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS routes(id INTEGER PRIMARY KEY, source TEXT NOT NULL, destination TEXT NOT NULL, UNIQUE(source,destination));
CREATE TABLE IF NOT EXISTS schedules(id INTEGER PRIMARY KEY, bus_id INTEGER NOT NULL REFERENCES buses(id), route_id INTEGER NOT NULL REFERENCES routes(id), departure TEXT, arrival TEXT, price REAL);
CREATE TABLE IF NOT EXISTS seats(id INTEGER PRIMARY KEY, bus_id INTEGER NOT NULL REFERENCES buses(id) ON DELETE CASCADE, seat_no INTEGER, blocked INTEGER DEFAULT 0, UNIQUE(bus_id,seat_no));
CREATE TABLE IF NOT EXISTS bookings(id TEXT PRIMARY KEY, user_id INTEGER REFERENCES users(id), schedule_id INTEGER REFERENCES schedules(id), journey_date TEXT, total REAL, status TEXT DEFAULT 'Confirmed');
CREATE TABLE IF NOT EXISTS booking_details(id INTEGER PRIMARY KEY, booking_id TEXT REFERENCES bookings(id), schedule_id INTEGER, journey_date TEXT, seat_no INTEGER, ticket_no TEXT UNIQUE, active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, booking_id TEXT REFERENCES bookings(id), amount REAL, status TEXT DEFAULT 'Paid');
-- One active booking per seat, per schedule, per date
CREATE UNIQUE INDEX IF NOT EXISTS one_seat ON booking_details(schedule_id,journey_date,seat_no) WHERE active=1;
"""

def connect():
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys=ON")
    return con

def query(sql, args=()):
    con = connect()
    try:
        with con:  # commits, or rolls back on error
            return con.execute(sql, args).fetchall()
    finally:
        con.close()

def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    return salt.hex() + ":" + hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100000).hex()

def add_bus(number, name, seats):
    con = connect()
    try:
        with con:
            bus = con.execute("INSERT INTO buses(number,name,seats) VALUES(?,?,?)", (number, name, seats)).lastrowid
            con.executemany("INSERT INTO seats(bus_id,seat_no) VALUES(?,?)", [(bus, n) for n in range(1, seats + 1)])
    finally:
        con.close()

def init():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    con = connect(); con.executescript(SCHEMA); con.close()
    if query("SELECT 1 FROM admin"):
        return
    query("INSERT INTO admin(username,password) VALUES(?,?)", ("admin", hash_password("admin123")))
    query("INSERT INTO users(name,email,phone,password) VALUES(?,?,?,?)",
          ("Demo User", "demo@example.com", "9876543210", hash_password("demo123")))
    add_bus("MH12AB1234", "Shivneri Express", 40)
    add_bus("MH14CD5678", "Sahyadri Travels", 32)
    for s, d in [("Pune", "Mumbai"), ("Pune", "Nashik")]:
        query("INSERT INTO routes(source,destination) VALUES(?,?)", (s, d))
    for row in [(1, 1, "07:00", "10:30", 450), (2, 1, "18:00", "21:45", 380), (2, 2, "09:00", "14:00", 400)]:
        query("INSERT INTO schedules(bus_id,route_id,departure,arrival,price) VALUES(?,?,?,?,?)", row)
