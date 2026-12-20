"""
compliance.py - KEV Compliance Tracker: the numbers for the dashboard.

The ComplianceTracker class takes a list of RemediationTask objects and works out
how compliant the company is.
"""

from datetime import date

import pandas as pd

BAD_STATUSES = ["OVERDUE", "LATE"]     # tasks that break compliance


class ComplianceTracker:
    """Works out compliance numbers from a list of RemediationTask objects."""

    def __init__(self, tasks, today=None):
        self.tasks = tasks
        self.today = today or date.today()

    def counts(self):
        """How many tasks have each status, e.g. {"OVERDUE": 20, "LATE": 2}."""
        result = {}
        for task in self.tasks:
            status = task.display_status(self.today)
            result[status] = result.get(status, 0) + 1
        return result

    def compliance_percent(self):
        """The % of tasks that are NOT overdue or fixed late. No tasks = 100%."""
        if len(self.tasks) == 0:
            return 100.0
        bad = sum(1 for task in self.tasks if task.display_status(self.today) in BAD_STATUSES)
        return round(100 * (len(self.tasks) - bad) / len(self.tasks), 1)

    def overdue_tasks(self):
        """Overdue tasks, the most overdue first."""
        overdue = [task for task in self.tasks if task.display_status(self.today) == "OVERDUE"]
        return sorted(overdue, key=lambda task: task.days_left(self.today))

    def due_soon(self, days=7):
        """Open tasks whose deadline is within the next few days."""
        return [
            task for task in self.tasks
            if task.display_status(self.today) in ("OPEN", "IN PROGRESS")
            and 0 <= task.days_left(self.today) <= days
        ]

    def overdue_by_asset(self):
        """How many overdue tasks each asset has."""
        return pd.Series([task.asset for task in self.overdue_tasks()], dtype="object").value_counts()