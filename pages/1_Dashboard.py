"""
pages/1_Dashboard.py - KEV Compliance Tracker: are we fixing exploited vulnerabilities on time?
"""

import pandas as pd
import streamlit as st

from app_model.assets import get_all_assets
from app_model.compliance import ComplianceTracker
from app_model.db import connect_database
from app_model.schema import create_asset_table, create_task_table
from app_model.session import require_login
from app_model.tasks import get_tasks

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("KEV Compliance Dashboard")
st.caption("Are we fixing the vulnerabilities attackers are using, before the deadline?")

conn = connect_database()
create_asset_table(conn)
create_task_table(conn)
tasks = get_tasks(conn)
assets = get_all_assets(conn)
conn.close()

if not tasks:
    st.info("No tasks yet. Add assets on the Assets page, then scan on the Remediation page.")
    st.stop()

tracker = ComplianceTracker(tasks)
counts = tracker.counts()
compliance = tracker.compliance_percent()
overdue = tracker.overdue_tasks()

# ---- headline numbers
c1, c2, c3, c4 = st.columns(4)
c1.metric("Compliance", f"{compliance}%")
c2.metric("Overdue tasks", len(overdue))
c3.metric("Open tasks", counts.get("OPEN", 0) + counts.get("IN PROGRESS", 0))
c4.metric("Assets tracked", len(assets))
st.progress(compliance / 100)

if overdue:
    st.error(f"{len(overdue)} task(s) are past their deadline.")
else:
    st.success("No overdue tasks. The company is on track.")

# ---- charts
left, right = st.columns(2)
left.subheader("Tasks by status")
left.bar_chart(pd.Series(counts))
right.subheader("Overdue tasks per asset")
if overdue:
    right.bar_chart(tracker.overdue_by_asset())
else:
    right.write("Nothing overdue.")

# ---- lists
st.subheader("Due in the next 7 days")
soon = tracker.due_soon(7)
if soon:
    st.dataframe(pd.DataFrame([task.to_row() for task in soon]), hide_index=True)
else:
    st.caption("Nothing is due in the next 7 days.")

st.subheader("Most overdue")
if overdue:
    st.dataframe(pd.DataFrame([task.to_row() for task in overdue[:10]]), hide_index=True)
else:
    st.caption("Nothing is overdue.")