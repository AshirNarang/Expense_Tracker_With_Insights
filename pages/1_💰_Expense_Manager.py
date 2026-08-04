import streamlit as st
import ui.expense_add as add
import ui.expense_search as search
import ui.expense_edit as edit
import ui.results_table as results
import ui.expense_delete as delete
import ui.expense_actions as expense_actions

tab1, tab2 = st.tabs(["Add Expense","Manage Expense"])

with tab1:

    add.show_add_expense()    

with tab2:

    search.show_search_expense()
    selected_id = results.show_results()
    if selected_id is not None:
        expense_actions.edit_delete_button(selected_id)
    edit.show_edit()
    delete.show_delete_expense()

    
