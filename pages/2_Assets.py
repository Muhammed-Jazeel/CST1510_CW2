"""
pages/2_Assets.py - KEV Compliance Tracker: add, change and delete company assets.
"""

import streamlit as st

from app_model.assets import CRITICALITY_LEVELS, Asset, add_asset, delete_asset, get_all_assets, update_criticality
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.schema import create_asset_table
from app_model.session import require_login

st.set_page_config(page_title="Assets", layout="wide")
require_login()

st.title("Assets")
st.caption("The company systems we check against the KEV list.")

conn = connect_database()
create_asset_table(conn)
kev = get_all_records(conn)

# ---- add an asset (vendor and product come from the KEV list, so they can be matched later)
st.subheader("Add an asset")
vendors = sorted(kev["vendor"].dropna().unique())
vendor = st.selectbox("Vendor (from the KEV list)", vendors)
products = sorted(kev[kev["vendor"] == vendor]["product"].dropna().unique())
product = st.selectbox("Product", products)
name = st.text_input("Asset name (e.g. Dubai HQ firewall)")
owner = st.text_input("Owner (team or person)")
criticality = st.selectbox("Criticality", CRITICALITY_LEVELS, index=2)

if st.button("Add asset"):
    ok, message = add_asset(conn, Asset(name, vendor, product, owner, criticality))
    if ok:
        st.success(message)
    else:
        st.error(message)

# ---- change or delete
left, right = st.columns(2)

with left:
    st.subheader("Change criticality")
    change_id = st.number_input("Asset id", min_value=1, step=1, key="change_id")
    new_level = st.selectbox("New criticality", CRITICALITY_LEVELS, key="new_level")
    if st.button("Save change"):
        if update_criticality(conn, int(change_id), new_level):
            st.success("Updated.")
        else:
            st.error("No asset has that id.")

with right:
    st.subheader("Delete an asset")
    delete_id = st.number_input("Asset id", min_value=1, step=1, key="delete_id")
    sure = st.checkbox("Yes, delete it for good")
    if st.button("Delete asset", disabled=not sure):
        if delete_asset(conn, int(delete_id)):
            st.success("Deleted.")
        else:
            st.error("No asset has that id.")

# ---- the table (last, so it shows any change made above)
st.subheader("All assets")
assets = get_all_assets(conn)
st.metric("Assets", len(assets))
st.dataframe(assets, hide_index=True)
conn.close()