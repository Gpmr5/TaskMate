import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
DATABASE_FILE = DATA_DIR / "taskmate.db"


def getConnection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_FILE, timeout = 10)
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def migrateDatabase(connection):
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(tasks)")

    existing_columns = {
        column[1]
        for column in cursor.fetchall()
    }

    if "due_date" not in existing_columns:
        cursor.execute("""
            ALTER TABLE tasks
            ADD COLUMN due_date TEXT
        """)

    if "updated_at" not in existing_columns:
        cursor.execute("""
            ALTER TABLE tasks
            ADD COLUMN updated_at TEXT
        """)

        cursor.execute("""
            UPDATE tasks
            SET updated_at = created_at
            WHERE updated_at IS NULL
        """)

    if "scheduled_at" not in existing_columns:
        cursor.execute(
            "ALTER TABLE tasks ADD COLUMN scheduled_at TEXT DEFAULT NULL"
        )

    if "schedule_executed" not in existing_columns:
        cursor.execute(
            """
            ALTER TABLE tasks
            ADD COLUMN schedule_executed INTEGER NOT NULL DEFAULT 0
            CHECK (schedule_executed IN (0, 1))
            """
        )

    if "reminder_minutes" not in existing_columns:
        cursor.execute(
            "ALTER TABLE tasks ADD COLUMN reminder_minutes INTEGER NOT NULL DEFAULT 0"
        )

    if "reminder_sent" not in existing_columns:
        cursor.execute(
            """
            ALTER TABLE tasks
            ADD COLUMN reminder_sent INTEGER NOT NULL DEFAULT 0
            CHECK (reminder_sent IN (0, 1))
            """
        )

    if "overdue_notified" not in existing_columns:
        cursor.execute(
            """
            ALTER TABLE tasks
            ADD COLUMN overdue_notified INTEGER NOT NULL DEFAULT 0
            CHECK (overdue_notified IN (0, 1))
            """
        )


def initializeDatabase():
    schema_file = PROJECT_ROOT / "database" / "schema.sql"

    connection = getConnection()

    try:
        schema = schema_file.read_text(encoding="utf-8")
        connection.executescript(schema)

        cursor = connection.execute("PRAGMA table_info(tasks)")
        columns = [row[1] for row in cursor.fetchall()]

        if "due_date" not in columns:
            connection.execute(
                "ALTER TABLE tasks ADD COLUMN due_date TEXT DEFAULT NULL"
            )
        if "updated_at" not in columns:
            connection.execute(
                "ALTER TABLE tasks ADD COLUMN updated_at TEXT DEFAULT NULL"
            )
        if "scheduled_at" not in columns:
            connection.execute(
                "ALTER TABLE tasks ADD COLUMN scheduled_at TEXT DEFAULT NULL"
            )
        if "schedule_executed" not in columns:
                connection.execute(
                    """
                    ALTER TABLE tasks
                    ADD COLUMN schedule_executed INTEGER NOT NULL DEFAULT 0
                    CHECK (schedule_executed IN (0, 1))
                    """
                )
        if "reminder_minutes" not in columns:
            connection.execute(
                """
                ALTER TABLE tasks
                ADD COLUMN reminder_minutes INTEGER NOT NULL DEFAULT 0
                """
            )
        if "reminder_sent" not in columns:
            connection.execute(
                """
                ALTER TABLE tasks
                ADD COLUMN reminder_sent INTEGER NOT NULL DEFAULT 0
                CHECK (reminder_sent IN (0, 1))
                """
            )
        if "overdue_notified" not in columns:
            connection.execute(
                """
                ALTER TABLE tasks
                ADD COLUMN overdue_notified INTEGER NOT NULL DEFAULT 0
                CHECK (overdue_notified IN (0, 1))
                """
            )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
        
    
    