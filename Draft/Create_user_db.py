import sqlite3

# Connect to database (creates file if it doesn’t exist)
conn = sqlite3.connect("users.db")
cursor = conn.cursor()

# Create table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
)
""")

# Add sample users (username, password, role)
users = [
    ("admin", "admin123", "Admin"),
    ("Kaven", "1", "Engineer"),
    ("manager", "manage2025", "Manager")
]

# Insert users (ignore duplicates)
for user in users:
    try:
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", user)
    except sqlite3.IntegrityError:
        pass  # Skip if already exists

# Commit and close
conn.commit()
conn.close()

print("✅ users.db created and sample users added!")
