"""
tasks.py - KEV Compliance Tracker: remediation tasks.

A task is one KEV vulnerability found on one asset, with a deadline.
The RemediationTask class works out the task's status (OVERDUE, COMPLIANT, ...).
"""

from datetime import date, timedelta

from app_model.assets import SLA_DAYS, get_all_assets
from app_model.records import get_all_records

TASK_STATUSES = ["OPEN", "IN PROGRESS", "FIXED", "RISK ACCEPTED"]   # what a user can choose
TRACK_FROM = "2026-01-01"    # only KEVs added from this date are checked (keeps the list a sensible size)


class RemediationTask:
    """One KEV vulnerability on one asset."""

    def __init__(self, task_id, asset, cve_id, vulnerability, due_date, status, closed_on=None, evidence=None):
        self.task_id = task_id
        self.asset = asset
        self.cve_id = cve_id
        self.vulnerability = vulnerability
        self.due_date = date.fromisoformat(due_date)
        self.status = status
        self.closed_on = date.fromisoformat(closed_on) if closed_on else None
        self.evidence = evidence or ""

    def days_left(self, today=None):
        """Days until the deadline (negative = days overdue)."""
        today = today or date.today()
        return (self.due_date - today).days

    def display_status(self, today=None):
        """The status shown to users, worked out from the saved status and the dates."""
        today = today or date.today()
        if self.status == "RISK ACCEPTED":
            return "RISK ACCEPTED"
        if self.status == "FIXED":
            return "COMPLIANT" if self.closed_on <= self.due_date else "LATE"
        if today > self.due_date:
            return "OVERDUE"
        return self.status           # OPEN or IN PROGRESS

    def to_row(self):
        """The task as a dictionary, for showing in a table."""
        return {
            "id": self.task_id,
            "asset": self.asset,
            "cve_id": self.cve_id,
            "vulnerability": self.vulnerability,
            "due_date": self.due_date.isoformat(),
            "days_left": self.days_left(),
            "status": self.display_status(),
            "evidence": self.evidence,
        }


# ---- matching assets to the KEV list --------------------------------------

def find_matches(assets, kev, track_from=TRACK_FROM):
    """Return (asset_id, cve_id, start_date, due_date) for every KEV that affects an asset."""
    recent = kev[kev["date_added"] >= track_from]
    matches = []
    for _, asset in assets.iterrows():
        vendor = asset["vendor"].lower()
        product = asset["product"].lower()
        same_vendor = recent["vendor"].str.lower() == vendor
        same_product = recent["product"].str.lower().apply(lambda p: product in p or p in product)

        for _, bug in recent[same_vendor & same_product].iterrows():
            start = date.fromisoformat(bug["date_added"])
            company_deadline = start + timedelta(days=SLA_DAYS[asset["criticality"]])
            cisa_deadline = date.fromisoformat(bug["due_date"])
            due = min(company_deadline, cisa_deadline)          # whichever comes first
            matches.append((int(asset["id"]), bug["cve_id"], start.isoformat(), due.isoformat()))
    return matches


def create_tasks(conn):
    """Check every asset against the KEV list and add any new tasks. Returns how many were added."""
    matches = find_matches(get_all_assets(conn), get_all_records(conn))
    cur = conn.cursor()
    before = conn.total_changes
    cur.executemany(
        "INSERT OR IGNORE INTO tasks (asset_id, cve_id, start_date, due_date) VALUES (?, ?, ?, ?)",
        matches,
    )
    conn.commit()
    return conn.total_changes - before


# ---- reading and updating tasks -------------------------------------------

def get_tasks(conn):
    """Every task as a RemediationTask object, earliest deadline first."""
    cur = conn.cursor()
    cur.execute("""
        SELECT t.id, a.name, t.cve_id, r.name, t.due_date, t.status, t.closed_on, t.evidence
        FROM tasks t
        JOIN assets a ON a.id = t.asset_id
        LEFT JOIN records r ON r.cve_id = t.cve_id
        ORDER BY t.due_date
    """)
    return [RemediationTask(*row) for row in cur.fetchall()]


def update_status(conn, task_id, new_status, evidence=""):
    """Change a task's status. Closing a task needs evidence. Returns (True or False, message)."""
    if new_status not in TASK_STATUSES:
        return False, "Unknown status."
    if new_status in ("FIXED", "RISK ACCEPTED") and evidence.strip() == "":
        return False, "Write what was done (evidence) before closing a task."
    closed_on = date.today().isoformat() if new_status == "FIXED" else None
    cur = conn.cursor()
    cur.execute(
        "UPDATE tasks SET status = ?, closed_on = ?, evidence = ? WHERE id = ?",
        (new_status, closed_on, evidence.strip(), task_id),
    )
    conn.commit()
    if cur.rowcount == 0:
        return False, "No task has that id."
    return True, "Task updated."