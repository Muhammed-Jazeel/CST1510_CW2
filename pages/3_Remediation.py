"""
pages/3_Remediation.py - KEV Compliance Tracker: the remediation tasks and their deadlines.
"""

import pandas as pd
import streamlit as st

from app_model.audit import log_action
from app_model.db import connect_database
from app_model.schema import create_audit_table, create_task_table
from app_model.session import is_admin, require_login
from app_model.tasks import TASK_STATUSES, create_tasks, get_tasks, update_status

st.set_page_config(page_title="Remediation", layout="wide")
require_login()
user = st.session_state["username"]

st.title("Remediation")
st.caption("Each task is one KEV vulnerability on one of our assets, with a deadline.")

conn = connect_database()
create_task_table(conn)
create_audit_table(conn)

# ---- scan: match assets to the KEV list
if st.button("Scan assets against the KEV list"):
    added = create_tasks(conn)
    log_action(conn, user, "Scanned assets", f"{added} new task(s)")
    st.success(f"{added} new task(s) created.")

# ---- update a task (only admins can accept risk)
st.subheader("Update a task")
choices = TASK_STATUSES if is_admin() else [s for s in TASK_STATUSES if s != "RISK ACCEPTED"]
left, right = st.columns([1, 2])
task_id = left.number_input("Task id", min_value=1, step=1)
new_status = left.selectbox("New status", choices)
evidence = right.text_area("Evidence / notes (required for FIXED and RISK ACCEPTED)")
if not is_admin():
    st.caption("Only admins can accept risk.")

if st.button("Save"):
    ok, message = update_status(conn, int(task_id), new_status, evidence)
    if ok:
        log_action(conn, user, f"Task set to {new_status}", f"Task {int(task_id)}: {evidence.strip()}")
        st.success(message)
    else:
        st.error(message)

# ---- the tasks table
tasks = get_tasks(conn)
conn.close()

if not tasks:
    st.info("No tasks yet. Add assets on the Assets page, then press Scan.")
    st.stop()

table = pd.DataFrame([task.to_row() for task in tasks])
statuses = sorted(table["status"].unique())
chosen = st.multiselect("Show status", statuses, default=statuses)
shown = table[table["status"].isin(chosen)]

st.subheader("Tasks")
st.caption(f"Showing {len(shown)} of {len(table)} tasks")
st.dataframe(shown, hide_index=True)

# ---- download for a manager or auditor
st.download_button(
    "Download compliance report (CSV)",
    shown.to_csv(index=False),
    file_name="kev_compliance_report.csv",
    mime="text/csv",
)