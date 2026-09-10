import streamlit as st
import database


# ============================================================
# CURRENT USER
# ============================================================

def get_current_user_id():
    if "user" not in st.session_state:
        return None

    if st.session_state.user is None:
        return None

    return st.session_state.user["id"]


# ============================================================
# EXPENSE FUNCTIONS
# ============================================================

def get_expense(id):
    user_id = get_current_user_id()

    if user_id is None:
        return None

    return database.get_details(
        id,
        user_id
    )


def add_expense(
    user_id,
    date,
    category,
    amount,
    description
):
    database.insert_expense(
        user_id,
        date,
        category,
        amount,
        description
    )


def search_expense(
    id_min,
    id_max,
    date_from,
    date_to,
    categories,
    amount_min,
    amount_max,
    description,
    sort
):
    user_id = get_current_user_id()

    if user_id is None:
        return []

    return database.dynamic_search(
        user_id,
        id_min,
        id_max,
        date_from,
        date_to,
        categories,
        amount_min,
        amount_max,
        description,
        sort
    )


def update_expense(
    id,
    date,
    category,
    amount,
    description
):
    user_id = get_current_user_id()

    if user_id is None:
        return

    return database.update_details(
        id,
        user_id,
        date,
        category,
        amount,
        description
    )


def delete_expense(id):
    user_id = get_current_user_id()

    if user_id is None:
        return

    database.delete_details(
        id,
        user_id
    )


def get_expenses():
    user_id = get_current_user_id()

    if user_id is None:
        return []

    return database.get_expense(
        user_id
    )


# ============================================================
# CATEGORIES
# ============================================================

def get_categories():
    user_id = get_current_user_id()

    if user_id is None:
        return []

    return database.get_categories(
        user_id
    )


def add_category(category_name):
    user_id = get_current_user_id()

    if user_id is None:
        return False, "You must be logged in."

    return database.add_category(
        user_id,
        category_name
    )


def delete_category(category_name):
    user_id = get_current_user_id()

    if user_id is None:
        return False, "You must be logged in."

    return database.delete_category(
        user_id,
        category_name
    )
