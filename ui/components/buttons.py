import streamlit as st


def search():
    return st.button("🔍 Search", use_container_width=True)


def add():
    return st.button("➕ Add Expense", use_container_width=True)


def save():
    return st.button("💾 Save", use_container_width=True)


def delete():
    return st.button("🗑 Delete", use_container_width=True)