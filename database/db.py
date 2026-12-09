
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "diet_assistant.db"


def get_connection():

    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    try:

        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                username TEXT,
                password_hash TEXT,
                profile_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Database migration
        cursor.execute("PRAGMA table_info(users)")

        existing_columns = [
            column["name"]
            for column in cursor.fetchall()
        ]

        if "username" not in existing_columns:

            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN username TEXT
            """)

        if "password_hash" not in existing_columns:

            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN password_hash TEXT
            """)

        if "profile_data" not in existing_columns:

            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN profile_data TEXT
            """)

        # Unique username
        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_users_username
            ON users(username COLLATE NOCASE)
        """)

        # Weekly plans table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS weekly_plans (
                plan_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                week_start TEXT NOT NULL,
                plan_type TEXT,
                plan_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (user_id)
                    REFERENCES users(user_id)
            )
        """)

        # Daily journal table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_journal (
                journal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                meal_notes TEXT,
                additional_foods TEXT,
                activity_status TEXT,
                activity_notes TEXT,
                hydration_notes TEXT,
                recipe_feedback TEXT,

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                UNIQUE(user_id, date),

                FOREIGN KEY (user_id)
                    REFERENCES users(user_id)
            )
        """)

        connection.commit()

        print("Database initialized successfully!")
        print("Database migration completed!")
        print("Database location:", DB_PATH)

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()


if __name__ == "__main__":

    initialize_database()
