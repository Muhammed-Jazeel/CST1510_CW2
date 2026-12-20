"""
tests/test_project.py - KEV Compliance Tracker: automatic checks.

They need no internet and no API key, and every test uses its own temporary database.
Run them from the CST1510_CW2 folder:  python -m pytest tests -v
"""

from datetime import date
from unittest.mock import MagicMock, patch

import pandas as pd
import requests

import fetch_data
from app_model.ai import ask_ai
from app_model.assets import Asset, add_asset
from app_model.compliance import ComplianceTracker
from app_model.db import connect_database
from app_model.records import search_records
from app_model.schema import create_asset_table, create_task_table, create_user_table
from app_model.tasks import RemediationTask, create_tasks, find_matches, get_tasks, update_status
from app_model.users import get_user, login_user, register_user

# A tiny fake KEV list: two new bugs and one old one (before TRACK_FROM)
KEV_ROWS = pd.DataFrame({
    "cve_id":     ["CVE-2026-0001", "CVE-2026-0002", "CVE-2025-0003"],
    "vendor":     ["Fortinet", "Microsoft", "Fortinet"],
    "product":    ["FortiOS", "Windows", "FortiOS"],
    "name":       ["Bug one", "Bug two", "Old bug"],
    "date_added": ["2026-03-01", "2026-03-01", "2025-05-01"],
    "due_date":   ["2026-03-22", "2026-03-22", "2025-05-22"],
    "ransomware": ["No", "Yes", "No"],
})


def make_db(tmp_path):
    """A fresh, empty database in a temporary folder for each test."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    create_asset_table(conn)
    create_task_table(conn)
    return conn


def make_kev_db(tmp_path):
    """A fresh database with the fake KEV list loaded."""
    conn = make_db(tmp_path)
    KEV_ROWS.to_sql("records", conn, index=False)
    return conn


def make_task(status="OPEN", due="2026-03-10", closed_on=None):
    """One RemediationTask, without a database."""
    return RemediationTask(1, "Dubai HQ firewall", "CVE-2026-0001", "Bug one", due, status, closed_on)


# ---- users and security ------------------------------------------------------

def test_register_then_login(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "longenough1")[0] is True
    assert login_user(conn, "anna", "longenough1")[0] is True


def test_wrong_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "anna", "not-the-password")[0] is False


def test_password_is_stored_as_a_hash(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    stored = get_user(conn, "anna")[2]
    assert stored != "longenough1" and stored.startswith("$2b$")      # a bcrypt hash


def test_sql_injection_in_column_name_is_blocked(tmp_path):
    conn = make_kev_db(tmp_path)
    try:
        search_records(conn, "vendor; DROP TABLE users", "x")
        assert False, "should have raised an error"
    except ValueError:
        pass


# ---- assets -------------------------------------------------------------------

def test_asset_with_empty_name_is_invalid():
    ok, message = Asset("", "Fortinet", "FortiOS").validate()
    assert ok is False


def test_duplicate_asset_name_is_refused(tmp_path):
    conn = make_db(tmp_path)
    add_asset(conn, Asset("Dubai HQ firewall", "Fortinet", "FortiOS"))
    ok, message = add_asset(conn, Asset("dubai hq firewall", "Cisco", "IOS XE"))
    assert ok is False


# ---- matching and deadlines -------------------------------------------------

def test_deadline_is_the_earlier_of_company_rule_and_cisa():
    assets = pd.DataFrame({"id": [1, 2], "vendor": ["Fortinet", "Microsoft"],
                           "product": ["FortiOS", "Windows"], "criticality": ["Critical", "Low"]})
    matches = find_matches(assets, KEV_ROWS, track_from="2026-01-01")
    # Critical = 7 days -> 8 March (before CISA's 22 March). Low = 60 days -> CISA's 22 March wins.
    assert (1, "CVE-2026-0001", "2026-03-01", "2026-03-08") in matches
    assert (2, "CVE-2026-0002", "2026-03-01", "2026-03-22") in matches
    assert len(matches) == 2          # the old 2025 bug is not tracked


def test_scanning_twice_does_not_make_duplicates(tmp_path):
    conn = make_kev_db(tmp_path)
    add_asset(conn, Asset("Dubai HQ firewall", "Fortinet", "FortiOS", "", "Critical"))
    assert create_tasks(conn) == 1
    assert create_tasks(conn) == 0


# ---- task status (edge cases on the deadline day) ------------------------------

def test_fixed_on_the_deadline_is_compliant_and_a_day_later_is_late():
    assert make_task("FIXED", due="2026-03-10", closed_on="2026-03-10").display_status() == "COMPLIANT"
    assert make_task("FIXED", due="2026-03-10", closed_on="2026-03-11").display_status() == "LATE"


def test_open_task_becomes_overdue_the_day_after_the_deadline():
    task = make_task("OPEN", due="2026-03-10")
    assert task.display_status(today=date(2026, 3, 10)) == "OPEN"
    assert task.display_status(today=date(2026, 3, 11)) == "OVERDUE"


def test_closing_a_task_needs_evidence(tmp_path):
    conn = make_kev_db(tmp_path)
    add_asset(conn, Asset("Dubai HQ firewall", "Fortinet", "FortiOS", "", "Critical"))
    create_tasks(conn)
    task_id = get_tasks(conn)[0].task_id
    assert update_status(conn, task_id, "FIXED", "")[0] is False
    assert update_status(conn, task_id, "FIXED", "Updated FortiOS")[0] is True


# ---- compliance ---------------------------------------------------------------

def test_compliance_percent():
    tasks = [make_task("OPEN", due="2026-03-10"),                          # overdue on 20 March
             make_task("FIXED", due="2026-03-10", closed_on="2026-03-09")]   # fixed on time
    assert ComplianceTracker(tasks, today=date(2026, 3, 20)).compliance_percent() == 50.0


def test_no_tasks_is_100_percent_not_a_crash():
    assert ComplianceTracker([]).compliance_percent() == 100.0


# ---- outside services (mocked: no internet, no key) ----------------------------

def test_ask_ai_with_a_fake_client():
    client = MagicMock()
    client.chat.completions.create.return_value.choices = [MagicMock(message=MagicMock(content="Staff laptops"))]
    answer = ask_ai("Which asset is most overdue?", pd.DataFrame({"asset": ["Staff laptops"]}), client=client)
    assert answer == "Staff laptops"


def test_failed_download_returns_none_instead_of_crashing():
    with patch("fetch_data.requests.get", side_effect=requests.ConnectionError("no internet")):
        assert fetch_data.get_data(fetch_data.URL, {}) is None