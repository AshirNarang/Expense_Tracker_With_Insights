import streamlit as st


def success(message):
    st.success(f"✅ {message}")


def warning(message):
    st.warning(f"⚠️ {message}")


def error(message):
    st.error(f"❌ {message}")