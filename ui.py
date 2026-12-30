"""Shared colors and widgets."""
import tkinter as tk
from tkinter import ttk, messagebox

NAVY, SKY, WHITE, LIGHT = "#0b1f4d", "#38a9e8", "#ffffff", "#eef5fb"

def button(parent, text, command, color=SKY):
    return tk.Button(parent, text=text, command=safe(command), bg=color, fg=WHITE, activebackground=NAVY,
                     activeforeground=WHITE, relief="flat", font=("Segoe UI", 10, "bold"), padx=14, pady=6, cursor="hand2")

def safe(action):
    """Show errors in a dialog instead of crashing."""
    def run():
        try: action()
        except Exception as e: messagebox.showerror("Error", str(e))
    return run

def form(parent, labels, hide=("Password",)):
    box = tk.Frame(parent, bg=LIGHT); box.pack(pady=8)
    entries = []
    for i, text in enumerate(labels):
        tk.Label(box, text=text, bg=LIGHT, fg=NAVY).grid(row=0, column=i, sticky="w", padx=4)
        e = ttk.Entry(box, show="*" if text in hide else "", width=18)
        e.grid(row=1, column=i, padx=4); entries.append(e)
    return entries

def table(parent, columns, rows):
    tree = ttk.Treeview(parent, columns=columns, show="headings", height=12)
    for c in columns:
        tree.heading(c, text=c); tree.column(c, width=95)
    for r in rows: tree.insert("", "end", values=r)
    tree.pack(fill="both", expand=True, padx=10, pady=8)
    return tree

def selected(tree):
    if not tree.selection(): raise ValueError("Select a row first.")
    return [str(v) for v in tree.item(tree.selection()[0], "values")]

def layout(app, title, menu):
    """Sidebar on the left; returns the content area."""
    app.clear()
    side = tk.Frame(app, bg=NAVY, width=190); side.pack(side="left", fill="y")
    tk.Label(side, text="🚌 SmartBus", bg=NAVY, fg=WHITE, font=("Segoe UI", 16, "bold")).pack(pady=20, padx=20)
    for text, cmd in menu: button(side, text, cmd, NAVY).pack(fill="x", padx=10, pady=3)
    body = tk.Frame(app, bg=LIGHT); body.pack(side="right", fill="both", expand=True)
    tk.Label(body, text=title, bg=LIGHT, fg=NAVY, font=("Segoe UI", 18, "bold")).pack(pady=12)
    return body
