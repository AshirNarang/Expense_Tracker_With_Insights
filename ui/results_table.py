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

def show_results():

    if "results" not in st.session_state:
        return None 

    results = st.session_state.results

    df = pd.DataFrame(results, columns=columns)

    st.dataframe(df)

    selected_id = st.selectbox("Select Expense",df["ID"],key="selected_expense")

    return selected_id

