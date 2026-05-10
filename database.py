import sqlite3
import os

DB_NAME = "Event_patro.db"  # Local file - works anywhere!

def init_database():
    """Create tables + load your screenshot sample data"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Events table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        display_number INTEGER,
        title TEXT NOT NULL,
        date TEXT NOT NULL,
        time TEXT NOT NULL,
        location TEXT NOT NULL,
        ticket_price REAL NOT NULL,
        available_tickets INTEGER NOT NULL,
        image_path TEXT
    )
    """)
    
    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)
    
    # Bookings table (your exact structure)
    cursor.execute("""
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
        booking_date TEXT NOT NULL
    )
    """)
    
    # ✅ INSERT YOUR SCREENSHOT DATA (exactly matches screenshot)
    sample_bookings = [
        ('Sampada', 'sampada@gmail.com', '98XXXXXXX1', "New Year's Eve", '2026-02-08', '20:00', 'KC Club', 2, 2000.00, '2026-02-07 21:30:39'),
        ('Santoshi', 'santoshi4824@student.ku.edu.np', '98XXXXXXX2', "New Year", '2026-02-08', '20:30', 'KC Club', 1, 1000.00, '2026-02-07 21:31:00'),
        ('Puja', 'puja@gmail.com', '98XXXXXXX3', 'New Year Party', '2026-02-08', '20:30', 'Bhutan', 1, 1000.00, '2026-02-07 21:31:20'),
        ('Pragya', 'pragya@gmail.com', '98XXXXXXX4', "New Year's Eve", '2026-02-08', '20:30', 'KC Club', 2, 2000.00, '2026-02-07 21:31:40')
    ]
    
    cursor.executemany("""
        INSERT OR IGNORE INTO bookings 
        (name, email, mobile, event_title, event_date, event_time, event_location, ticket_quantity, total_price, booking_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, sample_bookings)
    
    # Sample events
    sample_events = [
        (1, "New Year's Eve", '2026-02-08', '20:00', 'KC Club', 1000.00, 100, 'event1.jpg'),
        (2, "New Year Party", '2026-02-08', '20:30', 'Bhutan', 1000.00, 50, 'event2.jpg')
    ]
    cursor.executemany("""
        INSERT OR IGNORE INTO events 
        (display_number, title, date, time, location, ticket_price, available_tickets, image_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, sample_events)
    
    conn.commit()
    
    # Verify
    cursor.execute("SELECT COUNT(*) FROM bookings")
    bookings_count = cursor.fetchone()[0]
    print(f"✅ Database ready! {bookings_count} bookings, tables created.")
    
    conn.close()
    return True

if __name__ == "__main__":
    init_database()
