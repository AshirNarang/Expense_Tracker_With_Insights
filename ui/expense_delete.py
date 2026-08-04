import streamlit as st 
from services import expense_service 

def show_delete_expense():
    if "delete_id" not in st.session_state:
        return

    expense = expense_service.get_expense(st.session_state.edit_id)

    if st.button("Confirm"):
        expense_service.delete_expense(st.session_state.edit_id)
        st.success("Deleted")