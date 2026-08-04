import streamlit as st
import pandas as pd
from services import report_service


columns = [
    "ID",
    "Date",
    "Category",
    "Amount",
    "Description"
]

def show_report_filters():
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

    categories = st.multiselect("Category: ",report_service.CATEGORIES,key="search_category")

    col1 , col2 = st.columns(2)

    with col1:
        amount_min = st.number_input("Minimum Amount",key="search_amount_min")
    with col2:
        amount_max = st.number_input("Maximum Amount",key="search_amount_max")

    description = st.text_input("Description",key="search_description")

    sort = st.selectbox("Sort By: ",["None","Newest First","Oldest First","Highest Amount","Lowest Amount"],key="search_sort")

    if st.button("Search"):
        results = report_service.report_filter(id_min,id_max,date_from,date_to,categories,amount_min,amount_max,description,sort)
        st.session_state.results = results
        df = pd.DataFrame(results, columns=columns)
        