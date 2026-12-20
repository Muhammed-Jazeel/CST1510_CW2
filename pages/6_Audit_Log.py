"""
pages/6_Audit_Log.py - KEV Compliance Tracker: who did what, and when (admins only).
"""

import streamlit as st

from app_model.audit import get_audit_log
from app_model.db import connect_database
from app_model.schema import create_audit_table
from app_model.session import is_admin, require_login

st.set_page_config(page_title="Audit Log", layout="wide")
require_login()

st.title("Audit log")

if not is_admin():
    st.warning("Only admins can see the audit log.")
    st.stop()

conn = connect_database()
create_audit_table(conn)
log = get_audit_log(conn)
conn.close()

st.caption(f"{len(log)} action(s) recorded")
st.dataframe(log, hide_index=True)
