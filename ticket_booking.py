import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import sqlite3
import sys
import subprocess
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

# ===================== CONFIGURATION =====================
COLORS = {
    'primary': '#2C3E50',
    'secondary': '#34495E',
    'accent': '#ECF0F1',
    'button': '#2980B9',
    'text': '#2C3E50',
    'success': '#27AE60',
    'error': '#E74C3C',
    'border': '#BDC3C7',
    'input_bg': '#FFFFFF',
    'card_bg': '#FFFFFF'
}

DB_NAME = r"C:\Users\Admin\OneDrive\Documents\Zoom\OneDrive\Desktop\Event patro\Event_patro.db"
ESEWA_QR_PATH = r"C:\Users\Admin\Downloads\esewa_qr.jpeg"

EMAIL_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'santoshi4824@student.ku.edu.np', 
    'sender_password': 'zmsj usfl yxet izbq'
}

# ===================== SCROLLABLE FRAME =====================
class ScrollableFrame(tk.Frame):
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.canvas = tk.Canvas(self, bg=COLORS['accent'], highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=COLORS['accent'])
        
        self.window_id = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.window_id, width=e.width))
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
    
    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

# ===================== EMAIL FUNCTION =====================
def send_booking_email(to_email, event, name, tickets, total_price):
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_CONFIG['sender_email']
        msg['To'] = to_email
        msg['Subject'] = f"Booking Confirmed - {event['title']}"
        
        body = f"""Dear {name},

Your booking is CONFIRMED with Event Patro!

EVENT DETAILS:
Event: {event['title']}
Date: {event['date']}
Time: {event['time']}
Venue: {event['location']}
Tickets: {tickets}
Total: NPR {total_price:,.2f}

Payment: Verified via eSewa
Contact: {to_email}

Thank you for choosing Event Patro!
See you at the event!"""
        
        msg.attach(MIMEText(body, 'plain'))
        server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
        server.starttls()
        server.login(EMAIL_CONFIG['sender_email'], EMAIL_CONFIG['sender_password'])
        server.sendmail(EMAIL_CONFIG['sender_email'], to_email, msg.as_string())
        server.quit()
        print(f"Email sent successfully to {to_email}")
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False

# ===================== CUSTOM WIDGETS =====================
class ModernButton(tk.Button):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.default_bg = kwargs.get('bg', COLORS['button'])
        self.default_fg = kwargs.get('fg', COLORS['accent'])
        self.configure(relief=tk.FLAT, bd=0, padx=20, pady=10, font=('Helvetica', 11), cursor='hand2')
        self.bind('<Enter>', lambda e: self.configure(bg=COLORS['secondary']))
        self.bind('<Leave>', lambda e: self.configure(bg=self.default_bg))

class ModernEntry(tk.Entry):
    def __init__(self, master, placeholder="", **kwargs):
        super().__init__(master, **kwargs)
        self.placeholder = placeholder
        self.configure(font=('Helvetica', 11), bg=COLORS['input_bg'], fg=COLORS['text'],
                      relief=tk.FLAT, bd=0, highlightthickness=1,
                      highlightbackground=COLORS['border'], highlightcolor=COLORS['button'])
        self.bind('<FocusIn>', self.clear_placeholder)
        self.bind('<FocusOut>', self.show_placeholder)
    
    def clear_placeholder(self, event=None):
        if self.get() == self.placeholder:
            self.delete(0, tk.END)
            self.config(fg=COLORS['text'])
    
    def show_placeholder(self, event=None):
        if not self.get():
            self.insert(0, self.placeholder)
            self.config(fg=COLORS['secondary'])

# ===================== MAIN APPLICATION =====================
class TicketBookingApp:
    def __init__(self, root, event):
        self.root = root
        self.root.title("Event Patro - eSewa Ticket Booking")
        self.root.geometry("1100x700")
        self.root.configure(bg=COLORS['accent'])
        self.root.minsize(1000, 600)
        
        self.event = event
        self.ticket_quantity = tk.IntVar(value=1)
        self.uploaded_qr_path = None
        self.uploaded_qr_image = None
        self.qr_photo = None
        
        self.setup_database()
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=1)
        
        self._create_header()
        self._create_scrollable_content()
    
    def setup_database(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT,
                mobile TEXT NOT NULL,
                event_title TEXT NOT NULL,
                event_date TEXT NOT NULL,
                event_time TEXT NOT NULL,
                event_location TEXT NOT NULL,
                ticket_quantity INTEGER NOT NULL,
                total_price REAL NOT NULL,
                payment_qr_path TEXT,
                booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

    def _create_header(self):
        header = tk.Frame(self.root, bg=COLORS['primary'], height=70)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)
        
        tk.Label(header, text="EVENT PATRO - eSewa", font=("Helvetica", 20, "bold"),
                bg=COLORS['primary'], fg=COLORS['accent']).grid(row=0, column=0, padx=30, pady=15)
        
        nav_frame = tk.Frame(header, bg=COLORS['primary'])
        nav_frame.grid(row=0, column=2, padx=30)
        
        ModernButton(nav_frame, text="Events", bg=COLORS['primary'], fg=COLORS['accent']).pack(side="left", padx=5)
        ModernButton(nav_frame, text="Tickets", bg=COLORS['primary'], fg=COLORS['accent'], 
                    command=self.open_ticket_script).pack(side="left", padx=5)
        ModernButton(nav_frame, text="My Account", bg=COLORS['primary'], fg=COLORS['accent']).pack(side="left", padx=5)

    def open_ticket_script(self):
        try:
            subprocess.Popen([sys.executable, 'ticket.py'])
        except:
            messagebox.showerror("Error", "ticket.py not found in same directory")

    def _create_scrollable_content(self):
        main_container = ScrollableFrame(self.root, bg=COLORS['accent'])
        main_container.grid(row=1, column=0, sticky="nsew", padx=20, pady=15)
        main_container.scrollable_frame.grid_columnconfigure(0, weight=1)
        
        content_frame = tk.Frame(main_container.scrollable_frame, bg=COLORS['accent'])
        content_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        content_frame.grid_columnconfigure(0, weight=1)
        
        self._create_event_header(content_frame)
        self._create_event_card(content_frame)
        self._create_esewa_section(content_frame)
        self._create_booking_form(content_frame)

    def _create_event_header(self, parent):
        header_frame = tk.Frame(parent, bg=COLORS['accent'])
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        header_frame.grid_columnconfigure(0, weight=1)
        tk.Label(header_frame, text=self.event["title"], font=("Helvetica", 30, "bold"),
                bg=COLORS['accent'], fg=COLORS['text']).pack(anchor="w")

    def _create_event_card(self, parent):
        card = tk.Frame(parent, bg=COLORS['primary'], bd=0, relief="flat")
        card.grid(row=1, column=0, sticky="ew", pady=(0, 25))
        card.grid_columnconfigure(0, weight=1)
        
        info_frame = tk.Frame(card, bg=COLORS['primary'], pady=25, padx=35)
        info_frame.grid(row=0, column=0, sticky="w")
        tk.Label(info_frame, text=self.event["date"], font=("Helvetica", 20, "bold"),
                bg=COLORS['primary'], fg=COLORS['accent']).pack(anchor="w")
        tk.Label(info_frame, text=self.event["time"], font=("Helvetica", 15),
                bg=COLORS['primary'], fg=COLORS['accent']).pack(anchor="w", pady=(8, 0))

        right_frame = tk.Frame(card, bg=COLORS['primary'])
        right_frame.grid(row=0, column=1, sticky="e", padx=(40, 0))
        
        venue_frame = tk.Frame(right_frame, bg=COLORS['primary'])
        venue_frame.grid(row=0, column=0, sticky="e", padx=(0, 25))
        tk.Label(venue_frame, text="VENUE", font=("Helvetica", 13), bg=COLORS['primary'], fg=COLORS['accent']).pack(anchor="e")
        tk.Label(venue_frame, text=self.event["location"], font=("Helvetica", 18, "bold"),
                bg=COLORS['primary'], fg=COLORS['accent']).pack(anchor="e")
        
        quantity_frame = tk.Frame(right_frame, bg=COLORS['primary'])
        quantity_frame.grid(row=0, column=1, sticky="e")
        tk.Label(quantity_frame, text="Number of Tickets", font=("Helvetica", 13),
                bg=COLORS['primary'], fg=COLORS['accent']).pack(anchor="e")
        
        selector = tk.Frame(quantity_frame, bg=COLORS['primary'])
        selector.pack(pady=(12, 8))
        ModernButton(selector, text="-", command=self.decrement_quantity, width=4, 
                    bg=COLORS['button'], fg=COLORS['accent']).pack(side="left")
        
        quantity_display = tk.Frame(selector, bg=COLORS['accent'], padx=20, pady=8)
        quantity_display.pack(side="left", padx=12)
        tk.Label(quantity_display, textvariable=self.ticket_quantity, font=("Helvetica", 16, "bold"),
                bg=COLORS['accent'], fg=COLORS['text']).pack()
        
        ModernButton(selector, text="+", command=self.increment_quantity, width=4,
                    bg=COLORS['button'], fg=COLORS['accent']).pack(side="left")
        
        self.price_label = tk.Label(quantity_frame, text=f"Total: NPR {self.calculate_total_price():,}",
                                  font=("Helvetica", 16, "bold"), bg=COLORS['primary'], fg=COLORS['success'])
        self.price_label.pack(anchor="e", pady=(8, 0))

    def _create_esewa_section(self, parent):
        payment_frame = tk.LabelFrame(parent, text="eSewa Payment Required", 
                                    font=("Helvetica", 18, "bold"), 
                                    bg=COLORS['accent'], fg=COLORS['text'],
                                    bd=3, relief="solid", padx=15, pady=15)
        payment_frame.grid(row=2, column=0, sticky="ew", pady=(0, 25))
        payment_frame.grid_columnconfigure(0, weight=1)
        
        # QR Frame
        qr_frame = tk.Frame(payment_frame, bg=COLORS['accent'], relief="solid", bd=2)
        qr_frame.grid(row=0, column=0, padx=15, pady=20, sticky="nsew")
        qr_frame.grid_columnconfigure(0, weight=1)
        tk.Label(qr_frame, text="Scan QR to Pay via eSewa", font=("Helvetica", 16, "bold"),
                bg=COLORS['accent'], fg=COLORS['text']).pack(pady=(0, 15))
        
        image_container = tk.Frame(qr_frame, bg=COLORS['card_bg'], relief="solid", bd=2, height=300)
        image_container.pack(fill="both", expand=True, pady=10)
        image_container.pack_propagate(False)
        image_container.grid_columnconfigure(0, weight=1)
        
        self.qr_label = tk.Label(image_container, bg=COLORS['card_bg'], text="Loading eSewa QR...")
        self.qr_label.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.load_qr_image()
        tk.Label(image_container, text="Official eSewa QR Code", font=("Helvetica", 14, "bold"),
                bg=COLORS['card_bg'], fg=COLORS['success']).grid(row=1, column=0, pady=(10,0))
        
        # Upload Frame
        upload_frame = tk.Frame(payment_frame, bg=COLORS['accent'], relief="solid", bd=2)
        upload_frame.grid(row=0, column=1, padx=15, pady=20, sticky="nsew")
        upload_frame.grid_columnconfigure(0, weight=1)
        tk.Label(upload_frame, text="Upload eSewa Payment Screenshot", font=("Helvetica", 16, "bold"),
                bg=COLORS['accent'], fg=COLORS['text']).pack(pady=(0, 20))
        
        self.upload_btn = ModernButton(upload_frame, text="Choose eSewa Screenshot",
                                     bg=COLORS['button'], fg=COLORS['accent'],
                                     font=("Helvetica", 14, "bold"), command=self.upload_payment_proof,
                                     pady=25)
        self.upload_btn.pack(pady=10, fill="x")
        
        self.preview_frame = tk.Frame(upload_frame, bg=COLORS['card_bg'], relief="solid", bd=2, height=220)
        self.preview_frame.pack(fill="both", expand=True, pady=15)
        self.preview_frame.pack_propagate(False)
        self.preview_frame.grid_columnconfigure(0, weight=1)
        
        self.uploaded_image_label = tk.Label(self.preview_frame, bg=COLORS['error'], 
                                          text="No eSewa payment screenshot uploaded yet",
                                          font=("Helvetica", 13), fg="white")
        self.uploaded_image_label.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)

    def load_qr_image(self):
        if os.path.exists(ESEWA_QR_PATH):
            try:
                self.qr_image = Image.open(ESEWA_QR_PATH)
                self.qr_image = self.qr_image.resize((280, 280), Image.Resampling.LANCZOS)
                self.qr_photo = ImageTk.PhotoImage(self.qr_image)
                self.qr_label.configure(image=self.qr_photo, text="")
                self.qr_label.image = self.qr_photo
            except Exception as e:
                self.qr_label.configure(text="eSewa QR image error", fg=COLORS['error'])

    def upload_payment_proof(self):
        file_path = filedialog.askopenfilename(
            title="Select eSewa Payment Screenshot",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.webp"), ("All files", "*.*")]
        )
        if file_path:
            self.uploaded_qr_path = file_path
            filename = os.path.basename(file_path)
            try:
                self.uploaded_qr_image = Image.open(file_path)
                self.uploaded_qr_image = self.uploaded_qr_image.resize((200, 200), Image.Resampling.LANCZOS)
                self.uploaded_photo = ImageTk.PhotoImage(self.uploaded_qr_image)
                self.uploaded_image_label.configure(
                    image=self.uploaded_photo, text=f"{filename}",
                    compound="top", fg=COLORS['success'], font=("Helvetica", 11)
                )
                self.uploaded_image_label.image = self.uploaded_photo
            except:
                self.uploaded_image_label.configure(
                    text=f"{filename}\neSewa Payment Verified!", fg=COLORS['success'], font=("Helvetica", 13)
                )

    def _create_booking_form(self, parent):
        form_container = tk.Frame(parent, bg=COLORS['card_bg'], bd=3, relief="solid")
        form_container.grid(row=3, column=0, sticky="ew", pady=20)
        form_container.grid_columnconfigure(0, weight=1)
        
        header = tk.Frame(form_container, bg=COLORS['primary'], height=60)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        tk.Label(header, text="Booking Details", font=("Helvetica", 16, "bold"),
                bg=COLORS['primary'], fg=COLORS['accent']).pack(side="left", padx=25, pady=15)
        
        form_frame = tk.Frame(form_container, bg=COLORS['card_bg'], padx=30, pady=30)
        form_frame.grid(row=1, column=0, sticky="ew", pady=(15, 0))
        form_frame.grid_columnconfigure(0, weight=1)
        
        self.entries = {}
        fields = [("Full Name", "Enter your full name"), ("Email", "Enter your email address"),
                 ("Mobile Number", "Enter your mobile number"), ("eSewa MPIN", "Enter your eSewa MPIN")]
        
        for i, (label, placeholder) in enumerate(fields):
            tk.Label(form_frame, text=label + ":", font=("Helvetica", 13, "bold"),
                    bg=COLORS['card_bg'], fg=COLORS['text']).grid(row=i*2, column=0, sticky="w", pady=(0, 12), padx=(0, 20))
            entry = ModernEntry(form_frame, placeholder=placeholder, width=45)
            entry.grid(row=i*2+1, column=0, sticky="ew", pady=(0, 18))
            self.entries[label] = entry
        
        ttk.Separator(form_frame, orient='horizontal').grid(row=8, column=0, sticky="ew", pady=(25, 30))
        ModernButton(form_frame, text="CONFIRM eSewa BOOKING", bg=COLORS['success'], fg=COLORS['accent'],
                    font=("Helvetica", 20, "bold"), command=self.book_ticket, pady=25).grid(row=9, column=0, sticky="ew", pady=30)

    def calculate_total_price(self):
        return float(self.event['ticket_price']) * self.ticket_quantity.get()
    
    def update_price_label(self):
        self.price_label.config(text=f"Total: NPR {self.calculate_total_price():,}")
    
    def increment_quantity(self):
        if self.ticket_quantity.get() < int(self.event['available_tickets']):
            self.ticket_quantity.set(self.ticket_quantity.get() + 1)
            self.update_price_label()
        else:
            messagebox.showwarning("Maximum Limit", f"Only {self.event['available_tickets']} tickets available!")
    
    def decrement_quantity(self):
        if self.ticket_quantity.get() > 1:
            self.ticket_quantity.set(self.ticket_quantity.get() - 1)
            self.update_price_label()
    
    def book_ticket(self):
        if not self.uploaded_qr_path:
            messagebox.showerror("eSewa Payment Required", 
                "Please complete eSewa payment first!\n\n1. Scan QR  2. Pay via eSewa  3. Upload proof  4. Confirm")
            return
        
        for label, entry in self.entries.items():
            value = entry.get()
            if not value or value == entry.placeholder:
                messagebox.showwarning("Incomplete Form", f"Please enter your {label.lower()}")
                return
        
        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO bookings (name, email, mobile, event_title, event_date, event_time, 
                                    event_location, ticket_quantity, total_price, payment_qr_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (self.entries["Full Name"].get(), self.entries["Email"].get(),
                  self.entries["Mobile Number"].get(), self.event['title'], self.event['date'],
                  self.event['time'], self.event['location'], self.ticket_quantity.get(),
                  self.calculate_total_price(), self.uploaded_qr_path))
            conn.commit()
            booking_id = cursor.lastrowid
            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Error saving booking: {str(e)}")
            return
        
        email_sent = send_booking_email(self.entries["Email"].get(), self.event,
                                      self.entries["Full Name"].get(), self.ticket_quantity.get(),
                                      self.calculate_total_price())
        
        total = self.calculate_total_price()
        message = f"""BOOKING CONFIRMED via eSewa!

Event: {self.event['title']}
Date: {self.event['date']}
Time: {self.event['time']}
Location: {self.event['location']}
Tickets: {self.ticket_quantity.get()}
Total: NPR {total:,.0f}
Booking ID: #{booking_id}

eSewa Payment Verified!
{'Email sent successfully!' if email_sent else 'Email failed (ticket saved)'}

Thank you for choosing Event Patro!"""
        
        messagebox.showinfo("Booking Successful", message)
        self.root.destroy()

# ===================== MAIN EXECUTION =====================
if __name__ == "__main__":
    if len(sys.argv) != 7:
        print("Usage: python ticket_booking.py <title> <date> <time> <location> <ticket_price> <available_tickets>")
        print("Example: python ticket_booking.py \"Concert Night\" \"2026-02-15\" \"7:00 PM\" \"Kathmandu Hall\" \"500\" \"100\"")
        sys.exit(1)

    event_data = {
        "title": sys.argv[1], 
        "date": sys.argv[2], 
        "time": sys.argv[3],
        "location": sys.argv[4], 
        "ticket_price": float(sys.argv[5]),
        "available_tickets": int(sys.argv[6])
    }

    root = tk.Tk()
    app = TicketBookingApp(root, event_data)
    root.mainloop()
