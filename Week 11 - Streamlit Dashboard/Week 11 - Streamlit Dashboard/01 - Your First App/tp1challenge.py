import streamlit as st

st.title("Topic 1 Challenge")

name = st.text_input("Your name")

if "clicks" not in st.session_state:
    st.session_state.clicks = 0

if st.button("Click me"):
    st.session_state.clicks += 1

st.write("You typed:", name)
st.write("Button clicked:", st.session_state.clicks, "times")