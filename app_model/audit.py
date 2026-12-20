"""
audit.py - KEV Compliance Tracker: the audit log (who did what, and when).
"""

from datetime import datetime

import pandas as pd


def log_action(conn, username, action, details=""):
    """Save one action to the audit log."""
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO audit_log (happened_at, username, action, details) VALUES (?, ?, ?, ?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M"), username, action, details),
    )
    conn.commit()


def get_audit_log(conn):
    """Every action, newest first."""
    return pd.read_sql("SELECT happened_at, username, action, details FROM audit_log ORDER BY id DESC", conn)