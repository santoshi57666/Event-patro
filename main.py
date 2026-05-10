import tkinter as tk
from tkinter import ttk
import sqlite3
from tkinter import messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import subprocess

# Color Scheme
PRIMARY_COLOR = "#2C3F50"
SECONDARY_COLOR = "#34495E"
ACCENT_COLOR = "#ECF0F1"
BUTTON_COLOR = "#2980B9"
TEXT_COLOR = "#2C3E50"

# Admin Credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "root123"

class AdminDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Admin Panel - Events patro")
        self.root.geometry("1200x900")  # Increased height for scrolling
        self.root.configure(bg=ACCENT_COLOR)

        # Database setup
        self.setup_database()

        # Create scrollable canvas
        self.create_scrollable_content()

    def setup_database(self):
        """Ensure the database and tables exist."""
        conn = sqlite3.connect('Event_patro.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                mobile TEXT NOT NULL,
                event_title TEXT NOT NULL,
                event_date TEXT NOT NULL,
                event_time TEXT NOT NULL,
                event_location TEXT NOT NULL,
                ticket_quantity INTEGER NOT NULL,
                total_price REAL NOT NULL,
                booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                location TEXT NOT NULL,
                ticket_price REAL NOT NULL,
                available_tickets INTEGER NOT NULL
            )
        ''')
        
        conn.commit()
        conn.close()

    def create_scrollable_content(self):
        """Create scrollable main content."""
        # Main canvas with scrollbar
        self.canvas = tk.Canvas(self.root, bg=ACCENT_COLOR)
        self.scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=ACCENT_COLOR)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        # Pack canvas and scrollbar
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Bind mousewheel to canvas
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.scrollable_frame.bind("<MouseWheel>", self._on_mousewheel)

        # Create original UI inside scrollable frame
        self.create_header()
        self.create_main_content()
        self.display_total_tickets()
        self.display_event_tickets()

    def _on_mousewheel(self, event):
        """Handle mousewheel scrolling."""
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def create_header(self):
        """Create the header section."""
        header = tk.Frame(self.scrollable_frame, bg=PRIMARY_COLOR)
        header.pack(fill="x")

        title = tk.Label(header, text="Admin Dashboard -Event patro", 
                        font=("Helvetica", 24, "bold"), bg=PRIMARY_COLOR, fg=ACCENT_COLOR)
        title.pack(pady=20)

    def create_main_content(self):
        """Create the main content area."""
        main_frame = tk.Frame(self.scrollable_frame, bg=ACCENT_COLOR)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Grid configuration - Increased row weight for more space
        main_frame.grid_rowconfigure(0, weight=4)
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)
        main_frame.grid_columnconfigure(2, weight=0)

        # Create frames
        self.pie_chart_frame = tk.Frame(main_frame, bg=ACCENT_COLOR)
        self.pie_chart_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        self.line_graph_frame = tk.Frame(main_frame, bg=ACCENT_COLOR)
        self.line_graph_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        self.stats_frame = tk.Frame(main_frame, bg=ACCENT_COLOR)
        self.stats_frame.grid(row=0, column=2, rowspan=2, sticky="nsew", padx=5, pady=5)

        # Stats labels
        self.net_sales_label = tk.Label(self.stats_frame, text="Total Revenue (Rs):\n0.00", 
                                      font=("Helvetica", 18, "bold"), bg=ACCENT_COLOR, 
                                      fg=PRIMARY_COLOR, justify="left")
        self.net_sales_label.pack(pady=20, padx=10, anchor="nw")

        self.total_tickets_label = tk.Label(self.stats_frame, text="Total Tickets Sold:\n0", 
                                          font=("Helvetica", 18, "bold"), bg=ACCENT_COLOR, 
                                          fg=PRIMARY_COLOR, justify="left")
        self.total_tickets_label.pack(pady=20, padx=10, anchor="nw")

        # Event tickets frame
        self.event_tickets_frame = tk.Frame(self.stats_frame, bg=ACCENT_COLOR)
        self.event_tickets_frame.pack(fill="both", expand=True, padx=5, pady=5)

        # Buttons frame
        buttons_frame = tk.Frame(self.stats_frame, bg=ACCENT_COLOR)
        buttons_frame.pack(fill="both", expand=True, padx=5, pady=5)

        # Action buttons
        add_event_button = tk.Button(buttons_frame, text="Add Event", 
                                   bg=BUTTON_COLOR, fg=ACCENT_COLOR, 
                                   font=("Helvetica", 14), command=self.add_event)
        add_event_button.pack(fill="x", padx=10, pady=(10, 5))

        edit_event_button = tk.Button(buttons_frame, text="Edit Event", 
                                    bg=BUTTON_COLOR, fg=ACCENT_COLOR, 
                                    font=("Helvetica", 14), command=self.edit_event)
        edit_event_button.pack(fill="x", padx=10, pady=5)

        delete_event_button = tk.Button(buttons_frame, text="Delete Event", 
                                      bg=BUTTON_COLOR, fg=ACCENT_COLOR, 
                                      font=("Helvetica", 14), command=self.delete_event)
        delete_event_button.pack(fill="x", padx=10, pady=(5, 10))

        # Show graphs
        self.show_ticket_sales_graph()
        self.show_booking_line_graph()

    def show_ticket_sales_graph(self):
        """Display a pie chart of net sales by event - ORIGINAL code preserved"""
        try:
            conn = sqlite3.connect('Event_patro.db')
            cursor = conn.cursor()
            cursor.execute('''
                SELECT event_title, SUM(total_price) AS net_sales
                FROM bookings
                GROUP BY event_title
                ORDER BY net_sales DESC
            ''')
            data = cursor.fetchall()
            conn.close()

            if not data:
                messagebox.showinfo("No Data", "No sales data available.")
                return

            event_titles = [row[0] for row in data]
            net_sales = [row[1] for row in data]
            total_sales = sum(net_sales)
            labels = [
                f"{title}\nRs {sales:.2f} ({(sales / total_sales) * 100:.1f}%)"
                for title, sales in zip(event_titles, net_sales)
            ]

            fig = Figure(figsize=(5, 5), dpi=70)
            ax = fig.add_subplot(111)
            ax.pie(
                net_sales,
                labels=labels,
                autopct=None,
                startangle=90,
                colors=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd'],
            )
            ax.set_title("Net Sales by Event (Rs)", fontsize=16, weight='bold')

            for widget in self.pie_chart_frame.winfo_children():
                widget.destroy()

            canvas = FigureCanvasTkAgg(fig, master=self.pie_chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Error fetching sales data: {str(e)}")

    def show_booking_line_graph(self):
        """Display a line graph - ORIGINAL code preserved"""
        try:
            conn = sqlite3.connect('Event_patro.db')
            cursor = conn.cursor()

            cursor.execute('''
                SELECT event_title, booking_date, SUM(ticket_quantity) AS total_tickets
                FROM bookings
                GROUP BY event_title, booking_date
                ORDER BY booking_date ASC
            ''')
            data = cursor.fetchall()
            conn.close()

            if not data:
                messagebox.showinfo("No Data", "No booking data available.")
                return

            event_dates = sorted(set(row[1][:10] for row in data))
            events = sorted(set(row[0] for row in data))
            cumulative_tickets = {event: [0] * len(event_dates) for event in events}

            for row in data:
                event_title, booking_date, total_tickets = row
                date_index = event_dates.index(booking_date[:10])
                for i in range(date_index, len(event_dates)):
                    cumulative_tickets[event_title][i] += total_tickets

            fig = Figure(figsize=(5, 5), dpi=70)
            ax = fig.add_subplot(111)

            for event in events:
                ax.plot(event_dates, cumulative_tickets[event], marker='o', linestyle='-', label=event)

            ax.set_title("Cumulative Tickets Booked Over Time", fontsize=16, weight='bold')
            ax.set_xlabel("Booking Date")
            ax.set_ylabel("Total Tickets")
            ax.legend()

            for widget in self.line_graph_frame.winfo_children():
                widget.destroy()

            canvas = FigureCanvasTkAgg(fig, master=self.line_graph_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Error fetching booking data: {str(e)}")

    def display_total_tickets(self):
        """Display total revenue and number of tickets sold."""
        try:
            conn = sqlite3.connect('Event_patro.db')
            cursor = conn.cursor()
            cursor.execute('SELECT SUM(total_price), SUM(ticket_quantity) FROM bookings')
            data = cursor.fetchone()
            conn.close()

            total_revenue = data[0] if data[0] else 0.00
            total_tickets = data[1] if data[1] else 0

            self.net_sales_label.config(text=f"Total Revenue (Rs):\n{total_revenue:.2f}")
            self.total_tickets_label.config(text=f"Total Tickets Sold:\n{total_tickets}")

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Error fetching total tickets data: {str(e)}")

    def display_event_tickets(self):
        """Display events table."""
        for widget in self.event_tickets_frame.winfo_children():
            widget.destroy()

        columns = ("ID", "Title", "Date", "Time", "Location", "Price", "Available")
        self.event_tree = ttk.Treeview(
            self.event_tickets_frame,
            columns=columns,
            show="headings",
            height=8  # Increased height
        )

        for col in columns:
            self.event_tree.heading(col, text=col)
            self.event_tree.column(col, width=70)

        self.event_tree.pack(fill="both", expand=True)

        try:
            conn = sqlite3.connect("Event_patro.db")
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, title, date, time, location, ticket_price, available_tickets
                FROM events
            """)
            for row in cursor.fetchall():
                self.event_tree.insert("", "end", values=row)
            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    def add_event(self):
        """Handle adding an event."""
        try:
            subprocess.Popen(["python", "Create_event.py"])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open Create_event.py: {str(e)}")

    def edit_event(self):
        selected = self.event_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select an event first")
            return

        values = self.event_tree.item(selected)["values"]
        event_id = values[0]

        win = tk.Toplevel(self.root)
        win.title("Edit Event")
        win.geometry("350x420")

        labels = ["Title", "Date", "Time", "Location", "Ticket Price", "Available Tickets"]
        entries = []

        for i, label in enumerate(labels):
            tk.Label(win, text=label).pack(pady=2)
            entry = ttk.Entry(win)
            entry.pack(fill="x", padx=20)
            entry.insert(0, values[i + 1])
            entries.append(entry)

        def save_changes():
            try:
                conn = sqlite3.connect("Event_patro.db")
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE events SET
                        title=?,
                        date=?,
                        time=?,
                        location=?,
                        ticket_price=?,
                        available_tickets=?
                    WHERE id=?
                """, (
                    entries[0].get(),
                    entries[1].get(),
                    entries[2].get(),
                    entries[3].get(),
                    float(entries[4].get()),
                    int(entries[5].get()),
                    event_id
                ))
                conn.commit()
                conn.close()
                win.destroy()
                self.display_event_tickets()
                messagebox.showinfo("Success", "Event updated successfully")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(
            win,
            text="Save Changes",
            bg=BUTTON_COLOR,
            fg=ACCENT_COLOR,
            command=save_changes
        ).pack(pady=15)

    def delete_event(self):
        selected = self.event_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select an event first")
            return

        event_id = self.event_tree.item(selected)["values"][0]

        if not messagebox.askyesno("Confirm", "Are you sure you want to delete this event?"):
            return

        conn = sqlite3.connect("Event_patro.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM events WHERE id=?", (event_id,))
        conn.commit()
        conn.close()

        self.display_event_tickets()
        messagebox.showinfo("Success", "Event deleted successfully")

class LoginScreen:
    def __init__(self, root):
        self.root = root
        self.root.title("Login Page")
        self.root.geometry("900x500")
        self.root.configure(bg="#093675")
        self.root.resizable(False, False)

        self.create_login_ui()

    def create_login_ui(self):
        left_frame = tk.Frame(self.root, bg="#1a6be0", width=450, height=500)
        left_frame.pack(side="left", fill="both")

        canvas = tk.Canvas(left_frame, bg="#1a6be0", highlightthickness=0, width=450, height=500)
        canvas.pack(fill="both", expand=True)
        canvas.create_oval(-80, 50, 150, 280, fill="#2d63b4", outline="", stipple="gray50")
        canvas.create_oval(250, -90, 500, 160, fill="#4a90ff", outline="", stipple="gray50")
        canvas.create_oval(200, 300, 480, 580, fill="#0059d4", outline="", stipple="gray50")
        canvas.create_polygon(0, 350, 0, 500, 450, 500, 450, 400, 300, 350, 200, 370, 100, 330,
                            fill="#0f5ccc", outline="")
        canvas.create_text(40, 180, text="Hello,\nwelcome!", font=("Arial", 32, "bold"), fill="white", anchor="w")
        canvas.create_text(40, 260, text="BOOK SMARTER, CELEBRATE BETTER.", font=("Arial", 10),
                          fill="white", anchor="w")

        right_frame = tk.Frame(self.root, bg="white", width=450, height=500)
        right_frame.pack(side="right", fill="both")

        login_box = tk.Frame(right_frame, bg="white", bd=0)
        login_box.place(x=100, y=130)

        tk.Label(login_box, text="Username", font=("Arial", 14), bg="white").grid(row=0, column=0, sticky="w",
                                                                                pady=(0, 5))
        self.username_entry = ttk.Entry(login_box, width=30)
        self.username_entry.grid(row=1, column=0, padx=5, pady=(0, 15))

        tk.Label(login_box, text="Password", font=("Arial", 14), bg="white").grid(row=2, column=0, sticky="w",
                                                                                pady=(0, 5))
        self.password_entry = ttk.Entry(login_box, show="*", width=30)
        self.password_entry.grid(row=3, column=0, padx=5, pady=(0, 20))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Blue.TButton", font=("Arial", 12), padding=6, foreground="white", background="#1a6be0")
        style.map("Blue.TButton", background=[("active", "#1558b0")])

        login_btn = ttk.Button(login_box, text="Login", style="Blue.TButton", command=self.login)
        login_btn.grid(row=4, column=0, pady=10)

        self.root.bind("<Return>", lambda event: self.login())

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            self.root.destroy()
            root = tk.Tk()
            AdminDashboard(root)
            root.mainloop()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

if __name__ == "__main__":
    login_root = tk.Tk()
    LoginScreen(login_root)
    login_root.mainloop()
