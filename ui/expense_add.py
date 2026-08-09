import streamlit as st

from services import expense_service

from ui.components.headers import section_header
from ui.components.buttons import add
from ui.components.messages import success


def show_add_expense():

    section_header("➕ Add New Expense")

    with st.container(border=True):

        col1, col2 = st.columns(2)

        with col1:
            date = st.date_input(
                "Date",
                key="add_date"
            )

        with col2:
            category = st.selectbox(
                "Category",
                expense_service.CATEGORIES,
                key="add_category"
        )

        amount = st.number_input(
            "Amount",
            min_value=0.0,
            key="add_amount"
        )

        description = st.text_area(
            "Description",
            height=120,
            key="add_description"
        )

        if st.button("➕ Add Expense"):
            expense_service.add_expense(
                date,
                category,
                amount,
                description
            )

            st.success("Expense added successfully!")