import streamlit as st
from services import expense_service

def show_add_expense():
    st.title("Add Expense")
    date = st.date_input("Date", key= "add_date")
    category = st.selectbox("Category: ",expense_service.CATEGORIES, key="add_category")
    amount = st.number_input("Amount",key="add_amount")
    description = st.text_input("Description",key="add_description")

    if st.button("Add Expense"):
        expense_service.add_expense(date,category,amount,description)
        st.success("Expense added successfully!")