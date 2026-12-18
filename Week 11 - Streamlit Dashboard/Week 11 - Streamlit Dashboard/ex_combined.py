###
###PART 1
###

#1
import streamlit as st

st.title("cybersec roles")
st.header("welcome")
st.write("this app shows diff cybersec roles.")
st.markdown("**SOC analyst**, *Pentester*, and `grc analyst` are shown here.")
st.write("it shows roles and skills.")
st.write({"roles": 3})
st.write(["SOC analyst", "Pentester", "GRC analyst"])
st.write("This line...")
st.write("...comes after the one above.")
st.write("a soc alayst watches alerts(blue teaming).")
st.write("A Pentester finds weaknesses(red teaming).")
st.write("A GRC analyst checks the rules are followed.")         
#2
import streamlit as st
name = st.text_input("Your name")
count = st.slider("exp level", 0, 100, 50)
choice = st.selectbox("Role", ["SOC Analyst", "Pen Tester", "GRC Analyst"])
st.write(f"You picked: {choice}")
st.write(f"exp level is {count}")
if st.button("Start training"):
    st.write("Training started...")
if "count" not in st.session_state:
    st.session_state.count = 0
if st.button("Complete a lab"):
    st.session_state.count += 1
st.write("Labs completed:", st.session_state.count)

###Part2

##1
import pandas as pd
df = pd.DataFrame({
    "name": ["Jazeel", "albin", "aron"],
    "open_issues": [12, 3, 0],
    "status": ["WARNING", "OK", "OK"],
})
import pandas as pd
df = pd.DataFrame({
    "name": ["Jazeel", "albin", "aron"],
    "open_issues": [12, 3, 0],
    "status": ["WARNING", "OK", "OK"],
})
st.dataframe(df)
st.table(df.head(2))
st.metric("Active analysts", 11, delta=-1)
st.success("All systems secure")
st.warning("1 analyst has overdue tasks")
st.error("Firewall alert unresolved")


import pandas as pd
team = pd.DataFrame({
    "name": ["jazeel", "afnan", "albin", "aron"],
    "role": ["Pentester", "SOC analyst", "GRC analyst", "SOC analyst"],
    "certified": ["yes", "no", "yes", "no"],
})
st.dataframe(team)
flagged = len(team[team["certified"] == "no"])
st.metric("not certified", flagged)
if flagged == 0:
    st.success("everyone is certified")
else:
    st.warning(f"{flagged} team members need to get sum cert")


##2
import streamlit as st
import pandas as pd

df = pd.DataFrame({
    "name": ["Jazeel", "albin", "aron", "afnan"],
    "type": ["pen tester", "soc analyst", "grc analyst", "pen tester"],
    "open_issues": [12, 3, 0, 45],
})
options = ["all"] + sorted(df["type"].unique())
chosen_type = st.selectbox("Cyber role", options)
if chosen_type != "all":
    filtered = df[df["type"] == chosen_type]
else:
    filtered = df
st.dataframe(filtered)
st.metric("Analysts showing", len(filtered))
threshold = st.slider("Minimum open tasks", 0, 50, 0)
above_threshold = df[df["open_issues"] >= threshold]
st.write(f"{len(above_threshold)} analyst(s) with {threshold}+ open tasks")

show_only_flagged = st.checkbox("Show only analysts with open tasks")
if show_only_flagged:
    st.dataframe(df[df["open_issues"] > 0])
else:
    st.dataframe(df)
survey_df = pd.DataFrame({"category": ["lab", "quiz", "lab"], "score": [2, 5, 3]})
chosen_category = st.selectbox("Training category", ["all"] + sorted(survey_df["category"].unique()))
category_filtered = survey_df if chosen_category == "all" else survey_df[survey_df["category"] == chosen_category]
st.metric("Average training score", category_filtered["score"].mean())              # AI / Data Science
incidents_df = pd.DataFrame({"ip": ["10.0.0.5", "10.0.0.9"], "severity": ["high", "low"]})
chosen_severity = st.selectbox("Incident severity", ["all"] + sorted(incidents_df["severity"].unique()))
severity_filtered = incidents_df if chosen_severity == "all" else incidents_df[incidents_df["severity"] == chosen_severity]
st.dataframe(severity_filtered)                                             # Cyber Security
search = st.text_input("Search analysts by name")
name_filtered = df[df["name"].str.lower().str.contains(search.lower())]
st.dataframe(name_filtered)
both_filtered = df[(df["open_issues"] >= threshold) &
                   ((df["type"] == chosen_type) | (chosen_type == "all"))]
st.dataframe(both_filtered)
##3

import pandas as pd
import streamlit as st
df = pd.DataFrame({
    "day": pd.date_range("2026-01-01", periods=10),
    "city": ["Dubai ops center", "abu dhabi"] * 5,
    "sales": [12, 9, 15, 11, 18, 14, 20, 13, 22, 17],
})
st.title("security alerts")
cities = sorted(df["city"].unique())
chosen = st.multiselect("Offices", cities, default=cities)
minimum = st.number_input("Minimum alerts", min_value=0, value=0, step=1)
filtered = df[df["city"].isin(chosen) & (df["sales"] >= minimum)]
st.metric("Days shown", len(filtered))
if filtered.empty:
    st.warning("no days match these filters.")
else:
    st.line_chart(filtered.set_index("day")["sales"])
    st.dataframe(filtered, hide_index=True)
st.subheader("total alerts per office")
st.bar_chart(df.groupby("city")["sales"].sum())

### part 3
##1
###Part3

##1
import streamlit as st
import bcrypt
if "users" not in st.session_state:
    st.session_state.users = {}


def register(username, password):
    if username in st.session_state.users:
        return False
    st.session_state.users[username] = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    return True


def login(username, password):
    hashed = st.session_state.users.get(username)
    if hashed is None:
        return False
    return bcrypt.checkpw(password.encode(), hashed)
with st.form("register_form"):
    new_username = st.text_input("Choose a username")
    new_password = st.text_input("Choose a password", type="password")
    submitted = st.form_submit_button("Join the team")
if submitted:
    if register(new_username, new_password):
        st.success(f"Welcome to the epik security team, {new_username}.")
    else:
        st.error("That analyst username is already taken.")
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if not st.session_state.logged_in:
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        login_submitted = st.form_submit_button("Log in")

    if login_submitted:
        if login(username, password):
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Incorrect login.")
else:
    st.success("You are logged in to the epik sec console.")
if st.session_state.logged_in:
    st.write("SOC analyst: alert queue unlocked.")
    st.write("Pentester: lab targets unlocked.")
    st.write("GRC analyst: audit checklist unlocked.")

##2
import streamlit as st
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
def require_login():
    if not st.session_state.logged_in:
        st.warning("Please log in to see the epik sec console.")
        st.stop()
if st.sidebar.button("Log out"):
    st.session_state.logged_in = False
require_login()

st.title("epik sec Console")
st.write("Welcome, analyst. SOC, Pentester and GRC tools are unlocked.")



###part 4
##in a sep file inside wo4 folder

