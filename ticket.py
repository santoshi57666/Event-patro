import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# ===================== CONFIG =====================
DB_NAME = r"C:\Users\Admin\OneDrive\Documents\Zoom\OneDrive\Desktop\Event patro\Event_patro.db"

PRIMARY_COLOR = "#2C3E50"
SECONDARY_COLOR = "#34495E"
ACCENT_COLOR = "#ECF0F1"
BUTTON_COLOR = "#2980B9"
TEXT_COLOR = "#2C3E50"

# ===================== EMAIL CONFIG =====================
EMAIL_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'santoshi4824@student.ku.edu.np',
    'sender_password': 'zmsj usfl yxet izbq'
}


class TicketViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("Events Patro - Tickets")
        self.root.geometry("950x750")

        self.setup_database()
        self.create_header()
        self.create_main_content()
        self.refresh_tickets()

    # ===================== DATABASE =====================
    def setup_database(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                email TEXT,
                mobile TEXT,
                event_title TEXT,
                event_date TEXT,
                event_time TEXT,
                event_location TEXT,
                ticket_quantity INTEGER,
                total_price REAL,
                booking_date TEXT
            )
        """)
        conn.commit()
        conn.close()

    # ===================== HEADER =====================
    def create_header(self):
        header = tk.Frame(self.root, bg=PRIMARY_COLOR, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header, text="  Event Patro",
            font=("Arial", 18, "bold"),
            bg=PRIMARY_COLOR, fg=ACCENT_COLOR
        ).pack(side="left", padx=20, pady=10)

        tk.Button(header, text="Events", bg=PRIMARY_COLOR, fg=ACCENT_COLOR,
                  bd=0, font=("Arial", 10)).pack(side="left", padx=10)
        tk.Button(header, text="Tickets", bg=BUTTON_COLOR, fg=ACCENT_COLOR,
                  bd=0, font=("Arial", 10, "bold")).pack(side="left", padx=10)
        tk.Button(header, text="My Account", bg=PRIMARY_COLOR, fg=ACCENT_COLOR,
                  bd=0, font=("Arial", 10)).pack(side="left", padx=10)

    # ===================== MAIN UI =====================
    def create_main_content(self):
        content = tk.Frame(self.root, bg=ACCENT_COLOR)
        content.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(
            content, text="Booked Tickets",
            font=("Arial", 28, "bold"),
            bg=ACCENT_COLOR, fg=TEXT_COLOR
        ).grid(row=0, column=0, columnspan=7, pady=20)

        # Search
        search_frame = tk.Frame(content, bg=ACCENT_COLOR)
        search_frame.grid(row=1, column=0, columnspan=7, pady=15, sticky="ew")

        tk.Label(search_frame, text="Search:", bg=ACCENT_COLOR,
                 font=("Arial", 10, "bold")).pack(side="left")

        self.search_var = tk.StringVar()
        tk.Entry(search_frame, textvariable=self.search_var,
                 font=("Arial", 11), width=30).pack(side="left", padx=8)

        tk.Button(
            search_frame, text="Search",
            bg=BUTTON_COLOR, fg=ACCENT_COLOR,
            font=("Arial", 10, "bold"),
            command=self.search_tickets
        ).pack(side="left", padx=5)

        # ===================== TABLE =====================
        columns = (
            "SN", "Name", "Email", "Mobile", "Event",
            "Date", "Time", "Location",
            "Quantity", "Total (NPR)", "Booking Date"
        )

        self.tree = ttk.Treeview(content, columns=columns, show="headings", height=20)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=95)

        self.tree.column("SN", width=45)

        scrollbar = ttk.Scrollbar(content, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=2, column=0, columnspan=6, sticky="nsew", pady=10)
        scrollbar.grid(row=2, column=6, sticky="ns")

        # Buttons
        btn_frame = tk.Frame(content, bg=ACCENT_COLOR)
        btn_frame.grid(row=3, column=0, columnspan=7, pady=20)

        tk.Button(
            btn_frame, text="Delete",
            bg="#E74C3C", fg=ACCENT_COLOR,
            font=("Arial", 11, "bold"),
            width=10,
            command=self.delete_ticket
        ).pack(side="right", padx=10)

        tk.Button(
            btn_frame, text="Refresh",
            bg="#27AE60", fg=ACCENT_COLOR,
            font=("Arial", 11, "bold"),
            width=10,
            command=self.refresh_tickets
        ).pack(side="right", padx=5)

        content.grid_rowconfigure(2, weight=1)
        content.grid_columnconfigure(0, weight=1)

    # ===================== DATA =====================
    def refresh_tickets(self):
        self.tree.delete(*self.tree.get_children())

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT rowid, name, email, mobile, event_title,
                   event_date, event_time, event_location,
                   ticket_quantity, total_price, booking_date
            FROM bookings
            ORDER BY booking_date DESC
        """)
        rows = cursor.fetchall()
        conn.close()

        for index, row in enumerate(rows, start=1):
            self.tree.insert(
                "", "end",
                iid=row[0],
                values=(index,) + row[1:]
            )

    def delete_ticket(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a ticket to delete.")
            return

        if not messagebox.askyesno("Confirm", "Delete selected ticket(s)? This cannot be undone."):
            return

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        for item in selected:
            cursor.execute("DELETE FROM bookings WHERE rowid = ?", (item,))
        conn.commit()
        conn.close()

        self.refresh_tickets()
        messagebox.showinfo("Success", "Ticket deleted successfully!")

    def search_tickets(self):
        term = self.search_var.get().strip()
        self.tree.delete(*self.tree.get_children())

        if not term:
            self.refresh_tickets()
            return

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT rowid, name, email, mobile, event_title,
                   event_date, event_time, event_location,
                   ticket_quantity, total_price, booking_date
            FROM bookings
            WHERE name LIKE ? OR email LIKE ? OR mobile LIKE ? OR event_title LIKE ?
        """, (f"%{term}%", f"%{term}%", f"%{term}%", f"%{term}%"))
        rows = cursor.fetchall()
        conn.close()

        for index, row in enumerate(rows, start=1):
            self.tree.insert("", "end", iid=row[0], values=(index,) + row[1:])

    # ===================== EMAIL =====================
    def send_booking_email(self, booking_data):
        try:
            msg = MIMEMultipart()
            msg['From'] = EMAIL_CONFIG['sender_email']
            msg['To'] = booking_data['email']
            msg['Subject'] = "Event Patro - Booking Confirmed!"

            body = f"""EVENT PATRO - BOOKING CONFIRMATION

Customer: {booking_data['name']}
Event: {booking_data['event_title']}
Date: {booking_data['event_date']}
Time: {booking_data['event_time']}
Venue: {booking_data['event_location']}
Tickets: {booking_data['ticket_quantity']}
Total: NPR {booking_data['total_price']}

Thank you for booking with Event Patro!
"""
            msg.attach(MIMEText(body, 'plain'))

            server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
            server.starttls()
            server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
            server.sendmail(msg['From'], msg['To'], msg.as_string())
            server.quit()
            return True
        except Exception as e:
            messagebox.showerror("Email Error", str(e))
            return False


def main():
    root = tk.Tk()
    app = TicketViewer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
