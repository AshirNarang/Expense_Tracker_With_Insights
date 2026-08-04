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

def show_search_expense():

    st.header("Manage Expense")
    col1 , col2 = st.columns(2)
    with col1:
        id_min = st.number_input("Minimum ID",key="search_id_min")
    with col2:
        id_max = st.number_input("Maximum ID",key="search_id_max")

    use_date = st.checkbox("Filter by Date")

    if use_date:
        col1 , col2 = st.columns(2)
        with col1:
            date_from = st.date_input("From",key="search_date_from")
        with col2:
            date_to = st.date_input("To",key="search_date_to")
    else:
        date_from = None
        date_to = None

    categories = st.multiselect("Category: ",expense_service.CATEGORIES,key="search_category")

    col1 , col2 = st.columns(2)

    with col1:
        amount_min = st.number_input("Minimum Amount",key="search_amount_min")
    with col2:
        amount_max = st.number_input("Maximum Amount",key="search_amount_max")

    description = st.text_input("Description",key="search_description")

    sort = st.selectbox("Sort By: ",["None","Newest First","Oldest First","Highest Amount","Lowest Amount"],key="search_sort")

    if st.button("Search"):
        results = expense_service.search_expense(id_min,id_max,date_from,date_to,categories,amount_min,amount_max,description,sort)
        st.session_state.results = results
        df = pd.DataFrame(results, columns=columns)
        
        col1, col2 = st.columns(2)

        with col1:
            st.metric("Records Found", len(df))

        with col2:
            st.metric("Total Amount", f"₹{df['Amount'].sum():,.2f}")   