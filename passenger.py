from datetime import date, timedelta
from tkinter import messagebox
import booking, ticket, seat_selection
from database import query
from ui import *

def menu(app):
    return [("Search Buses", lambda: search(app)), ("My Bookings", lambda: history(app)), ("Logout", app.welcome)]

def search(app):
    body = layout(app, f"Welcome, {app.user[1]}", menu(app))
    src, dst, day = form(body, ["Source", "Destination", "Date (YYYY-MM-DD)"])
    src.insert(0, "Pune"); dst.insert(0, "Mumbai"); day.insert(0, str(date.today() + timedelta(1)))
    found = {"date": ""}

    def run():
        rows = booking.search(src.get().strip(), dst.get().strip(), day.get().strip())
        found["date"] = day.get().strip()
        tree.delete(*tree.get_children())
        for r in rows: tree.insert("", "end", values=r)
        if not rows: messagebox.showinfo("Search", "No buses available.")

    def choose():
        row = selected(tree)
        seat_selection.show(app, int(row[0]), found["date"], float(row[5]), lambda: search(app))

    button(body, "Search", run).pack()
    tree = table(body, ("ID", "Bus Name", "Bus No.", "Departure", "Arrival", "Price"), [])
    button(body, "Choose Seats", choose).pack(pady=8)

def history(app):
    body = layout(app, "My Bookings", menu(app))
    rows = query(booking.LIST_SQL + " WHERE k.user_id=?", (app.user[0],))
    tree = table(body, booking.COLUMNS, rows)

    def cancel():
        booking_id = selected(tree)[0]
        if messagebox.askyesno("Cancel", f"Cancel booking {booking_id}?"):
            booking.cancel(booking_id); history(app)

    def print_it():
        row = selected(tree)
        if row[8] != "Confirmed": raise ValueError("This booking is cancelled.")
        ticket.print_ticket(row[0])

    button(body, "Print Ticket", print_it).pack(pady=3)
    button(body, "Cancel Booking", cancel, "#d64545").pack(pady=3)
