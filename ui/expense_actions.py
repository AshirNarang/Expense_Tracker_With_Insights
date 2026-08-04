import streamlit as st


def edit_delete_button(selected_id):
    if st.button("Edit"):
        st.session_state.edit_id = selected_id

    if st.button("Delete"):
        st.session_state.delete_id = selected_id