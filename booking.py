"""Search, seat availability, booking and cancellation."""
import uuid, sqlite3
from datetime import datetime
from database import connect, query

def departure_time(date, time):
    return datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")

def search(source, destination, date):
    datetime.strptime(date, "%Y-%m-%d")  # raises ValueError if invalid
    rows = query("""SELECT s.id,b.name,b.number,s.departure,s.arrival,s.price FROM schedules s
        JOIN buses b ON b.id=s.bus_id JOIN routes r ON r.id=s.route_id
        WHERE lower(r.source)=lower(?) AND lower(r.destination)=lower(?) ORDER BY s.departure""", (source, destination))
    return [r for r in rows if departure_time(date, r[3]) > datetime.now()]

def seat_map(schedule_id, date):
    seats = query("SELECT t.seat_no,t.blocked FROM seats t JOIN schedules s ON s.bus_id=t.bus_id WHERE s.id=? ORDER BY t.seat_no", (schedule_id,))
    taken = {r[0] for r in query("SELECT seat_no FROM booking_details WHERE schedule_id=? AND journey_date=? AND active=1", (schedule_id, date))}
    return [(no, bool(blocked) or no in taken) for no, blocked in seats]

def book(user_id, schedule_id, date, seats):
    booking_id = "BK" + uuid.uuid4().hex[:8].upper()
    con = connect()
    try:
        with con:  # one transaction: all seats are booked, or none
            total = con.execute("SELECT price FROM schedules WHERE id=?", (schedule_id,)).fetchone()[0] * len(seats)
            con.execute("INSERT INTO bookings(id,user_id,schedule_id,journey_date,total) VALUES(?,?,?,?,?)", (booking_id, user_id, schedule_id, date, total))
            for n in seats:
                con.execute("INSERT INTO booking_details(booking_id,schedule_id,journey_date,seat_no,ticket_no) VALUES(?,?,?,?,?)",
                            (booking_id, schedule_id, date, n, f"{booking_id}-{n}"))
            con.execute("INSERT INTO payments(booking_id,amount) VALUES(?,?)", (booking_id, total))
    except sqlite3.IntegrityError:
        raise ValueError("A selected seat was just booked. Please choose again.")
    finally:
        con.close()
    return booking_id

LIST_SQL = """SELECT k.id,u.name,b.name,r.source||' - '||r.destination,k.journey_date,s.departure,
    (SELECT group_concat(seat_no) FROM booking_details WHERE booking_id=k.id),k.total,k.status
    FROM bookings k JOIN users u ON u.id=k.user_id JOIN schedules s ON s.id=k.schedule_id
    JOIN buses b ON b.id=s.bus_id JOIN routes r ON r.id=s.route_id"""
COLUMNS = ("Booking ID", "Passenger", "Bus", "Route", "Date", "Time", "Seats", "Total", "Status")

def cancel(booking_id):
    date, time, status = query("SELECT k.journey_date,s.departure,k.status FROM bookings k JOIN schedules s ON s.id=k.schedule_id WHERE k.id=?", (booking_id,))[0]
    if status != "Confirmed" or departure_time(date, time) <= datetime.now():
        raise ValueError("Only upcoming, confirmed bookings can be cancelled.")
    con = connect()
    try:
        with con:
            con.execute("UPDATE bookings SET status='Cancelled' WHERE id=?", (booking_id,))
            con.execute("UPDATE booking_details SET active=0 WHERE booking_id=?", (booking_id,))
            con.execute("UPDATE payments SET status='Refunded' WHERE booking_id=?", (booking_id,))
    finally:
        con.close()
