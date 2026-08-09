import streamlit as st


def card(title):
    container = st.container(border=True)

    with container:
        st.subheader(title)

    return container