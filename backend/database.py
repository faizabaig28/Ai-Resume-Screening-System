import sqlite3
import os


# ============================================================
# DATABASE PATH
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DATA_DIR = os.path.join(
    BASE_DIR,
    "data"
)

DATABASE = os.path.join(
    DATA_DIR,
    "resume_screening.db"
)


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_db_connection():

    os.makedirs(
        DATA_DIR,
        exist_ok=True
    )

    connection = sqlite3.connect(
        DATABASE
    )

    # Allows us to use column names instead of indexes
    connection.row_factory = sqlite3.Row

    # Enable foreign-key relationships
    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    return connection


# ============================================================
# CREATE DATABASE TABLES
# ============================================================

def init_database():

    connection = get_db_connection()

    cursor = connection.cursor()


    # ========================================================
    # 1. USERS
    # ========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL,

            email TEXT NOT NULL UNIQUE,

            password TEXT NOT NULL,

            role TEXT NOT NULL
                CHECK (
                    role IN (
                        'applicant',
                        'recruiter',
                        'admin'
                    )
                ),

            created_at DATETIME
                DEFAULT CURRENT_TIMESTAMP
        )
    """)


    # ========================================================
    # 2. JOBS
    # ========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            recruiter_id INTEGER NOT NULL,

            title TEXT NOT NULL,

            description TEXT,

            required_skills TEXT,

            created_at DATETIME
                DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (recruiter_id)
                REFERENCES users(id)
                ON DELETE CASCADE
        )
    """)


    # ========================================================
    # 3. APPLICATIONS
    # ========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            applicant_id INTEGER NOT NULL,

            job_id INTEGER NOT NULL,

            resume_filename TEXT,

            resume_path TEXT,

            ai_score REAL DEFAULT 0,

            application_status TEXT
                DEFAULT 'Applied',

            recruiter_recommendation TEXT
                DEFAULT 'Pending',

            admin_decision TEXT
                DEFAULT 'Pending',

            applied_at DATETIME
                DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (applicant_id)
                REFERENCES users(id)
                ON DELETE CASCADE,

            FOREIGN KEY (job_id)
                REFERENCES jobs(id)
                ON DELETE CASCADE
        )
    """)


    # ========================================================
    # 4. NOTIFICATIONS
    # ========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notifications (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            sender_id INTEGER,

            receiver_id INTEGER NOT NULL,

            application_id INTEGER,

            notification_type TEXT NOT NULL,

            message TEXT NOT NULL,

            is_read INTEGER DEFAULT 0,

            created_at DATETIME
                DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (sender_id)
                REFERENCES users(id)
                ON DELETE SET NULL,

            FOREIGN KEY (receiver_id)
                REFERENCES users(id)
                ON DELETE CASCADE,

            FOREIGN KEY (application_id)
                REFERENCES applications(id)
                ON DELETE CASCADE
        )
    """)


    # ========================================================
    # SAVE
    # ========================================================

    connection.commit()

    connection.close()


# ============================================================
# VERIFY DATABASE
# ============================================================

def show_tables():

    connection = get_db_connection()

    tables = connection.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """).fetchall()

    connection.close()

    print()
    print("Tables in database:")

    for table in tables:

        print(
            " -",
            table["name"]
        )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    init_database()

    print()
    print("==============================================")
    print(" SQLite Database Initialized Successfully")
    print("==============================================")

    print()
    print("Database location:")
    print(DATABASE)

    show_tables()

    print()