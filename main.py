"""
main.py - KEV Compliance Tracker: the home page. Register and log in here.

Run it:  streamlit run main.py
"""

import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user
from app_model.records import count_records
from load_data import setup_database

st.set_page_config(page_title="KEV Compliance Tracker", layout="wide")
init_session()

conn = connect_database()
create_user_table(conn)
# First run (for example online): the database is empty, so build it from DATA/raw.csv
try:
    ready = count_records(conn) > 0
except Exception:          # no records table yet
    ready = False
if not ready:
    try:
        admin_name = st.secrets.get("ADMIN_USERNAME")
        admin_password = st.secrets.get("ADMIN_PASSWORD")
    except Exception:      # no secrets file on this computer
        admin_name = admin_password = None
    with st.spinner("Setting up the database for the first time..."):
        setup_database(conn, admin_name, admin_password)

st.title("KEV Compliance Tracker")
st.caption("Track whether actively exploited vulnerabilities on our systems are fixed before the deadline.")

if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']} ({st.session_state['role']}).")
    st.write("Use the menu on the left: **Dashboard**, **Assets**, **Remediation**, **KEV Explorer** and **Ask AI**.")
    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])          # the username and role stored in the database
                st.rerun()
            else:
                st.error(message)

    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")
        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(conn, new_name, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()
