"""
pages/4_KEV_Explorer.py - KEV Compliance Tracker: browse CISA's Known Exploited Vulnerabilities list.
"""

from datetime import date, timedelta

import streamlit as st

from app_model.assets import get_all_assets
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.schema import create_asset_table
from app_model.session import require_login

st.set_page_config(page_title="KEV Explorer", layout="wide")
require_login()

st.title("KEV Explorer")
st.caption("CISA's Known Exploited Vulnerabilities list: bugs that attackers are using right now.")

conn = connect_database()
create_asset_table(conn)
try:
    kev = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("No KEV data yet. Run `python fetch_data.py` and `python load_data.py` first.")
    st.stop()
assets = get_all_assets(conn)
conn.close()

# mark the KEVs from vendors the company uses
our_vendors = set(assets["vendor"].str.lower())
kev["our_vendor"] = kev["vendor"].str.lower().isin(our_vendors).map({True: "Yes", False: "No"})

# ---- headline numbers
last_30_days = (date.today() - timedelta(days=30)).isoformat()
c1, c2, c3 = st.columns(3)
c1.metric("KEVs in the list", len(kev))
c2.metric("Linked to ransomware", int((kev["ransomware"] == "Yes").sum()))
c3.metric("Added in the last 30 days", int((kev["date_added"] >= last_30_days).sum()))

# ---- filters
left, middle, right = st.columns(3)
search = left.text_input("Search (CVE, vendor, product or name)")
vendor = middle.selectbox("Vendor", ["all"] + sorted(kev["vendor"].dropna().unique()))
only_ours = right.checkbox("Only vendors we use")
only_ransomware = right.checkbox("Only ransomware-linked")

shown = kev
if search:
    text = search.lower()
    match = False
    for column in ["cve_id", "vendor", "product", "name"]:
        match = match | shown[column].fillna("").str.lower().str.contains(text, regex=False)
    shown = shown[match]
if vendor != "all":
    shown = shown[shown["vendor"] == vendor]
if only_ours:
    shown = shown[shown["our_vendor"] == "Yes"]
if only_ransomware:
    shown = shown[shown["ransomware"] == "Yes"]

shown = shown.sort_values("date_added", ascending=False)
st.caption(f"Showing {len(shown)} of {len(kev)} KEVs, newest first")
st.dataframe(
    shown[["cve_id", "vendor", "product", "name", "date_added", "due_date", "ransomware", "our_vendor", "required_action"]],
    hide_index=True,
)