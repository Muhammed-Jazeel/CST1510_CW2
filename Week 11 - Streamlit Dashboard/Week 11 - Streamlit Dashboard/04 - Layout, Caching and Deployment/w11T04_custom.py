import time

import pandas as pd
import streamlit as st

st.set_page_config(page_title="epik sec Console")

st.title("epik sec Walkthrough 4")
st.sidebar.selectbox("Cyber role", ["SOC analyst", "Pentester", "GRC analyst"])

df = pd.DataFrame({
    "place": ["Dubai ops center", "abu dhabi", "Sharjah", "Al Ain", "Ajman"],
    "mag": [5.8, 4.2, 3.1, 6.4, 2.7],
})

#two metrics side by side
left, right = st.columns(2)
left.metric("Offices with alerts", len(df))
right.metric("Highest severity", df["mag"].max())

#bar chart of a numeric column
st.bar_chart(df.set_index("place")["mag"])

#two identical buttons need different keys
st.button("Acknowledge alert", key="click_left")
st.button("Acknowledge alert", key="click_right")


@st.cache_data
def count_strong(minimum):
    time.sleep(2)
    return len(df[df["mag"] >= minimum])


st.write("Offices with severity 5 or more:", count_strong(5))