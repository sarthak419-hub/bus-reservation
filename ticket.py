"""Creates a printable HTML ticket and opens it in the browser."""
import html, pathlib, webbrowser
from database import query
from booking import LIST_SQL, COLUMNS

def print_ticket(booking_id):
    row = query(LIST_SQL + " WHERE k.id=?", (booking_id,))[0]
    lines = "".join(f"<tr><th align=left>{k}</th><td>{html.escape(str(v))}</td></tr>" for k, v in zip(COLUMNS, row))
    folder = pathlib.Path(__file__).resolve().parent / "database"
    path = folder / f"{booking_id}.html"
    path.write_text(f"<meta charset=utf-8><body style='font-family:sans-serif'><h2 style='color:#0b1f4d'>Smart Bus Ticket</h2>"
                    f"<table border=1 cellpadding=8>{lines}</table><p><button onclick='print()'>Print</button></p>", encoding="utf-8")
    webbrowser.open(path.as_uri())
