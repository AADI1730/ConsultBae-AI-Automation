import sqlite3
from pathlib import Path


# ==========================================
# DATABASE PATH
# ==========================================

DB_PATH = Path("database/consultbae.db")


# ==========================================
# CONNECT TO DATABASE
# ==========================================

connection = sqlite3.connect(DB_PATH)

cursor = connection.cursor()


# ==========================================
# REMOVE OLD PEOPLE TABLE
# ==========================================

print("\n" + "=" * 70)
print("DATABASE REBUILD")
print("=" * 70)

print("\nRemoving old people table...")

cursor.execute("DROP TABLE IF EXISTS people")


# ==========================================
# CREATE FRESH PEOPLE TABLE
# ==========================================

print("Creating fresh people table...")

cursor.execute("""
CREATE TABLE people (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT,

    email TEXT,

    phone TEXT,

    city TEXT,

    experience_years REAL,

    current_ctc REAL,

    skills TEXT,

    gig_rate TEXT,

    gig_status TEXT,

    verified INTEGER,

    projects_completed INTEGER,

    sources TEXT
)
""")


# ==========================================
# SAVE CHANGES
# ==========================================

connection.commit()

connection.close()


# ==========================================
# RESULT
# ==========================================

print("\nOld people table removed.")
print("Fresh people table created.")

print("\nDatabase rebuild completed successfully.")

print("\nDatabase:")
print(DB_PATH)