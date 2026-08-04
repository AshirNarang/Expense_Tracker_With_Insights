import streamlit as st
from services import expense_service
import pandas as pd

columns = [
    "ID",
    "Date",
    "Category",
    "Amount",
    "Description"
]


def show_edit():

    if "edit_id" not in st.session_state:
        return

    expense = expense_service.get_expense(st.session_state.edit_id)

    date = st.date_input("Date: ",expense[1])
    category = st.selectbox("Category: ",expense_service.CATEGORIES,index=expense_service.CATEGORIES.index(expense[2]))
    amount = st.number_input("Amount: ",expense[3])
    description = st.text_input("Description: ",expense[4])

    if st.button("Save"):

        expense_service.update_expense(st.session_state.edit_id,date,category,amount,description)

        st.success("Updated")
