"""Admin dashboard, bus/route/schedule management, seats and reports."""
import csv
from tkinter import messagebox, filedialog
import booking
from database import query, add_bus
from ui import *

def menu(app):
    pages = [("Dashboard", dashboard), ("Buses", buses), ("Routes", routes), ("Schedules & Prices", schedules),
             ("Seats", seats), ("Passengers", passengers), ("Bookings & Reports", reports)]
    return [(t, lambda f=f: f(app)) for t, f in pages] + [("Logout", app.welcome)]

def dashboard(app):
    body = layout(app, "Dashboard", menu(app))
    cards = tk.Frame(body, bg=LIGHT); cards.pack(pady=30)
    stats = [("Buses", "SELECT count(*) FROM buses"), ("Passengers", "SELECT count(*) FROM users"),
             ("Confirmed Bookings", "SELECT count(*) FROM bookings WHERE status='Confirmed'"),
             ("Revenue (₹)", "SELECT coalesce(sum(amount),0) FROM payments WHERE status='Paid'")]
    for i, (name, sql) in enumerate(stats):
        tk.Label(cards, text=f"{query(sql)[0][0]}\n{name}", bg=WHITE, fg=NAVY, width=18, height=4,
                 font=("Segoe UI", 13, "bold")).grid(row=i // 2, column=i % 2, padx=8, pady=8)

def crud(app, title, labels, columns, select, table_name, insert, update=None):
    """One screen used to add, update and delete records."""
    body = layout(app, title, menu(app))
    entries = form(body, labels)
    tree = table(body, columns, query(select))
    refresh = lambda: crud(app, title, labels, columns, select, table_name, insert, update)

    def values():
        v = [e.get().strip() for e in entries]
        if not all(v): raise ValueError("Fill in every field.")
        return v

    def fill(_):
        if tree.selection():
            for e, v in zip(entries, selected(tree)[1:]):
                e.delete(0, "end"); e.insert(0, v)

    def add(): insert(values()); refresh()
    def change(): key = selected(tree)[0]; update(key, values()); refresh()
    def delete():
        key = selected(tree)[0]
        if messagebox.askyesno("Delete", "Delete this record?"):
            query(f"DELETE FROM {table_name} WHERE id=?", (key,)); refresh()

    tree.bind("<<TreeviewSelect>>", fill)
    button(body, "Add", add).pack(pady=2)
    if update: button(body, "Update Selected", change).pack(pady=2)
    button(body, "Delete Selected", delete, "#d64545").pack(pady=2)

def buses(app):
    def insert(v):
        if not 1 <= int(v[2]) <= 60: raise ValueError("Seats must be 1 to 60.")
        add_bus(v[0], v[1], int(v[2]))
    def update(key, v):
        if str(query("SELECT seats FROM buses WHERE id=?", (key,))[0][0]) != v[2]:
            raise ValueError("Seat count cannot be changed. Add a new bus instead.")
        query("UPDATE buses SET number=?,name=? WHERE id=?", (v[0], v[1], key))
    crud(app, "Bus Management", ["Number", "Name", "Seats"], ("ID", "Number", "Name", "Seats"),
         "SELECT * FROM buses", "buses", insert, update)

def routes(app):
    crud(app, "Route Management", ["Source", "Destination"], ("ID", "Source", "Destination"), "SELECT * FROM routes", "routes",
         lambda v: query("INSERT INTO routes(source,destination) VALUES(?,?)", v))

def schedules(app):
    def check(v):
        booking.departure_time("2000-01-01", v[2]); booking.departure_time("2000-01-01", v[3])
        if float(v[4]) <= 0: raise ValueError("Price must be positive.")
        return v
    def update(key, v):
        if query("SELECT 1 FROM bookings WHERE schedule_id=?", (key,)) and \
           list(query("SELECT bus_id,route_id FROM schedules WHERE id=?", (key,))[0]) != [int(v[0]), int(v[1])]:
            raise ValueError("This schedule has bookings; bus and route cannot change.")
        query("UPDATE schedules SET bus_id=?,route_id=?,departure=?,arrival=?,price=? WHERE id=?", check(v) + [key])
    crud(app, "Schedules & Prices (IDs from Buses and Routes)", ["Bus ID", "Route ID", "Departure", "Arrival", "Price"],
         ("ID", "Bus ID", "Route ID", "Departure", "Arrival", "Price"), "SELECT * FROM schedules", "schedules",
         lambda v: query("INSERT INTO schedules(bus_id,route_id,departure,arrival,price) VALUES(?,?,?,?,?)", check(v)), update)

def seats(app):
    body = layout(app, "Block / Unblock Seats", menu(app))
    tree = table(body, ("ID", "Bus", "Seat", "Blocked (1=yes)"),
                 query("SELECT t.id,b.number,t.seat_no,t.blocked FROM seats t JOIN buses b ON b.id=t.bus_id ORDER BY b.id,t.seat_no"))
    def toggle():
        row = selected(tree)
        query("UPDATE seats SET blocked=1-blocked WHERE id=?", (row[0],))
        tree.set(tree.selection()[0], "Blocked (1=yes)", 1 - int(row[3]))
    button(body, "Block / Unblock (future bookings)", toggle).pack(pady=8)

def passengers(app):
    body = layout(app, "Passengers", menu(app))
    table(body, ("ID", "Name", "Email", "Phone"), query("SELECT id,name,email,phone FROM users"))

def reports(app):
    body = layout(app, "Bookings & Reports", menu(app))
    (text,) = form(body, ["Search (ID, name, route, date, status)"])
    def matching():
        key = text.get().strip().lower()
        return [r for r in query(booking.LIST_SQL) if key in " ".join(map(str, r)).lower()]
    def search():
        tree.delete(*tree.get_children())
        for r in matching(): tree.insert("", "end", values=r)
    def export():
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="booking_report.csv")
        if path:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                csv.writer(f).writerows([booking.COLUMNS] + matching())
    button(body, "Search", search).pack()
    tree = table(body, booking.COLUMNS, query(booking.LIST_SQL))
    button(body, "Export Report (CSV)", export).pack(pady=8)
