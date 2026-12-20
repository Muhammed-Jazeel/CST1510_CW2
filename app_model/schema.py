"""
schema.py - create the tables.
"""


def create_user_table(conn):
    """Create the users table if it is not there yet."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'user'
        )
    """)
    conn.commit()


def create_asset_table(conn):
    """Create the assets table: the company systems we track."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS assets (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL UNIQUE COLLATE NOCASE,
            vendor      TEXT NOT NULL,
            product     TEXT NOT NULL,
            owner       TEXT,
            criticality TEXT NOT NULL DEFAULT 'Medium'
        )
    """)
def create_task_table(conn):
    """Create the tasks table: one KEV vulnerability on one asset, with a deadline."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_id   INTEGER NOT NULL,
            cve_id     TEXT NOT NULL,
            start_date TEXT NOT NULL,
            due_date   TEXT NOT NULL,
            status     TEXT NOT NULL DEFAULT 'OPEN',
            closed_on  TEXT,
            evidence   TEXT,
            UNIQUE (asset_id, cve_id)
        )
    """)
    conn.commit()
def create_audit_table(conn):
    """Create the audit_log table: who did what, and when."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            happened_at TEXT NOT NULL,
            username    TEXT NOT NULL,
            action      TEXT NOT NULL,
            details     TEXT
        )
    """)
    