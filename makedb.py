import sqlite3

def init_db():
    conn = sqlite3.connect("leave.db")
    cur = conn.cursor()

    # Create students table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        roll_no TEXT UNIQUE,
        name TEXT,
        password TEXT
    )
    """)

    # Insert sample student
    cur.execute("""
    INSERT OR IGNORE INTO students (roll_no, name, password)
    VALUES ('101', 'Test Student', '1234')
    """)
        # Create faculty table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS faculty (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
        """)

    # Create leave_requests table with all necessary columns
    # Removed the UNIQUE constraint on roll_no here because a student 
    # should be able to apply for leave more than once!
    cur.execute("""
CREATE TABLE IF NOT EXISTS leave_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_no TEXT,
    student_name TEXT,
    from_date TEXT,
    to_date TEXT,
    reason TEXT,
    status TEXT DEFAULT 'Pending'
)
""")

    # Insert default admin if not exists
    cur.execute("INSERT OR IGNORE INTO faculty (username, password) VALUES ('admin', 'admin123')")

    conn.commit()
    conn.close()
    print("Database initialized successfully!")

if __name__ == "__main__":
    init_db()