import streamlit as st
import ui.expense_add as add
import ui.expense_search as search
import ui.expense_edit as edit
import ui.results_table as results
import ui.expense_delete as delete
import ui.expense_actions as expense_actions
from ui.components.headers import page_header
from ui.components.metrics import metric_row
from services import expense_service

left, center, right = st.columns([1,3,1])

with center:

    page_header(
        "💰 Expense Manager",
        "Track, organize and manage your daily expenses."
    )

    records = expense_service.get_expenses()

    total_expenses = len(records)

    total_amount = sum(row[3] for row in records) if records else 0

    categories = len(set(row[2] for row in records)) if records else 0

    metric_row(
        total_expenses,
        total_amount,
        categories
    )

    st.divider()

    tab1, tab2 = st.tabs([
        "➕ Add Expense",
        "🗂 Manage Expense"
    ])

    with tab1:
        add.show_add_expense()

    with tab2:
        search.show_search_expense()

        selected_id = results.show_results()

        if selected_id is not None:
            expense_actions.edit_delete_button(selected_id)

        edit.show_edit()
        delete.show_delete_expense()
