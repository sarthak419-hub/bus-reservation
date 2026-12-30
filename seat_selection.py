import tkinter as tk
from tkinter import messagebox
import booking, ticket
from ui import *

def show(app, schedule_id, date, price, back):
    body = layout(app, "Select Seats", [("← Back", back)])
    tk.Label(body, text="Green: available   Red: booked   Blue: selected", bg=LIGHT).pack()
    grid = tk.Frame(body, bg=LIGHT); grid.pack(pady=10)
    total = tk.Label(body, text="Total: ₹0", bg=LIGHT, fg=NAVY, font=("Segoe UI", 14, "bold"))
    chosen = set()

    def toggle(n, b):
        chosen.symmetric_difference_update({n})
        b.config(bg=SKY if n in chosen else "#2e9e5b")
        total.config(text=f"Total: ₹{len(chosen) * price:g}")

    for i, (n, taken) in enumerate(booking.seat_map(schedule_id, date)):
        b = tk.Button(grid, text=n, width=4, fg=WHITE, bg="#d64545" if taken else "#2e9e5b", state="disabled" if taken else "normal")
        b.config(command=lambda n=n, b=b: toggle(n, b))
        col = i % 4
        b.grid(row=i // 4, column=col + (col > 1), padx=(20 if col == 2 else 3, 3), pady=2)

    def confirm():
        if not chosen: raise ValueError("Select at least one seat.")
        if not messagebox.askyesno("Confirm", f"Book seats {sorted(chosen)} for ₹{len(chosen) * price:g}?"): return
        booking_id = booking.book(app.user[0], schedule_id, date, sorted(chosen))
        messagebox.showinfo("Booked", f"Booking ID: {booking_id}")
        back()
        ticket.print_ticket(booking_id)

    total.pack()
    button(body, "Confirm Booking", confirm).pack(pady=8)
