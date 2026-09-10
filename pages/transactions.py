import streamlit as st
import pandas as pd

import database

from services import expense_service
from utils.currency import (
    format_currency,
    convert_currency,
    get_currency_symbol,
)


# =========================================================
# USER CHECK
# =========================================================

user = st.session_state.get("user")

if not user:
    st.error("Please log in to continue.")
    st.stop()


# =========================================================
# USER CURRENCY
# =========================================================

preferences = database.get_user_preferences(user["id"])
display_currency = preferences.get("currency", "INR")
currency_symbol = get_currency_symbol(display_currency)


# =========================================================
# SESSION STATE FOR ROW SELECTION
# =========================================================

if "transaction_selected_ids" not in st.session_state:
    st.session_state.transaction_selected_ids = set()


# =========================================================
# ADD EXPENSE DIALOG
# =========================================================

@st.dialog("Add Expense", width="small")
def add_expense_dialog():

    st.html(
        """
        <div class="expense-modal-icon">＋</div>
        <div class="modal-title">Add a new expense</div>
        <div class="modal-subtitle">Quickly record what you spent.</div>
        """
    )

    expense_date = st.date_input(
        "Date",
        key="transactions_add_date"
    )

    category = st.selectbox(
        "Category",
        expense_service.get_categories(),
        key="transactions_add_category"
    )

    amount = st.number_input(
        f"Amount ({display_currency})",
        min_value=0.0,
        step=10.0,
        format="%.2f",
        key="transactions_add_amount"
    )

    description = st.text_input(
        "Description",
        placeholder="What was this expense for?",
        key="transactions_add_description"
    )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    if st.button(
        "Save Expense",
        type="primary",
        width="stretch"
    ):

        if amount <= 0:
            st.error(
                f"Please enter an amount greater than {currency_symbol}0."
            )
            return

        try:
            amount_inr = convert_currency(
                amount,
                from_currency=display_currency,
                to_currency="INR"
            )

            expense_service.add_expense(
                user["id"],
                expense_date,
                category,
                float(amount_inr),
                description.strip()
            )

            st.success("Expense added successfully!")
            st.rerun()

        except Exception as e:
            st.error(f"Could not save expense: {e}")


# =========================================================
# EDIT EXPENSE DIALOG
# =========================================================

@st.dialog("Edit Expense", width="small")
def edit_expense_dialog(expense_id):

    expense = expense_service.get_expense(expense_id)

    if not expense:
        st.error("This expense could not be found.")
        return

    st.html(
        """
        <div class="dialog-icon">✏️</div>
        <div class="dialog-title">Edit expense</div>
        <div class="dialog-subtitle">Update the details of this transaction.</div>
        """
    )

    expense_date = st.date_input(
        "Date",
        value=expense[1],
        key=f"edit_date_{expense_id}"
    )

    category = st.selectbox(
        "Category",
        expense_service.get_categories(),
        index=(
            expense_service.get_categories().index(expense[2])
            if expense[2] in expense_service.get_categories()
            else 0
        ),
        key=f"edit_category_{expense_id}"
    )

    # Database amount is INR. Display it in the user's currency.
    display_amount = float(
        convert_currency(
            expense[3],
            from_currency="INR",
            to_currency=display_currency
        )
    )

    amount = st.number_input(
        f"Amount ({display_currency})",
        min_value=0.0,
        value=display_amount,
        step=10.0,
        format="%.2f",
        key=f"edit_amount_{expense_id}"
    )

    description = st.text_input(
        "Description",
        value=expense[4] or "",
        key=f"edit_description_{expense_id}"
    )

    if st.button(
        "Save Changes",
        type="primary",
        width="stretch",
        key=f"save_edit_{expense_id}"
    ):

        if amount <= 0:
            st.error(
                f"Amount must be greater than {currency_symbol}0."
            )
            return

        try:
            amount_inr = convert_currency(
                amount,
                from_currency=display_currency,
                to_currency="INR"
            )

            expense_service.update_expense(
                expense_id,
                expense_date,
                category,
                float(amount_inr),
                description.strip()
            )

            st.success("Expense updated successfully.")
            st.rerun()

        except Exception as e:
            st.error(f"Could not update expense: {e}")


# =========================================================
# SINGLE DELETE DIALOG
# =========================================================

@st.dialog("Delete Expense", width="small")
def delete_expense_dialog(expense_id):

    expense = expense_service.get_expense(expense_id)

    if not expense:
        st.error("This expense could not be found.")
        return

    st.html(
        """
        <div class="delete-icon">🗑️</div>
        <div class="dialog-title">Delete this expense?</div>
        <div class="dialog-subtitle">This action cannot be undone.</div>
        """
    )

    st.html(
        f"""
        <div class="delete-preview">
            <div class="delete-row">
                <span>Category</span>
                <strong>{expense[2]}</strong>
            </div>
            <div class="delete-row">
                <span>Amount</span>
                <strong>{format_currency(expense[3], display_currency, 'INR')}</strong>
            </div>
            <div class="delete-row">
                <span>Date</span>
                <strong>{expense[1].strftime('%d %b %Y')}</strong>
            </div>
            <div class="delete-row">
                <span>Description</span>
                <strong>{expense[4] or '—'}</strong>
            </div>
        </div>
        """
    )

    confirm_col, cancel_col = st.columns(2)

    with confirm_col:
        if st.button(
            "Delete",
            type="primary",
            width="stretch",
            key=f"confirm_delete_{expense_id}"
        ):
            expense_service.delete_expense(expense_id)
            st.session_state.transaction_selected_ids.discard(expense_id)
            st.rerun()

    with cancel_col:
        if st.button(
            "Cancel",
            width="stretch",
            key=f"cancel_delete_{expense_id}"
        ):
            st.rerun()


# =========================================================
# BULK DELETE DIALOG
# =========================================================

@st.dialog("Delete Expenses", width="small")
def bulk_delete_dialog(expense_ids, source_df):

    st.html(
        """
        <div class="delete-icon">🗑️</div>
        <div class="dialog-title">Delete selected expenses?</div>
        <div class="dialog-subtitle">
            These transactions will be permanently deleted. This action cannot be undone.
        </div>
        """
    )

    selected_expenses = source_df[
        source_df["ID"].isin(expense_ids)
    ].copy()

    count = len(selected_expenses)
    total = selected_expenses["Amount"].sum()

    st.html(
        f"""
        <div class="bulk-summary">
            <div class="bulk-summary-row">
                <span>Transactions</span>
                <strong>{count}</strong>
            </div>
            <div class="bulk-summary-row">
                <span>Total amount</span>
                <strong>{format_currency(total, display_currency, 'INR')}</strong>
            </div>
        </div>
        """
    )

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    confirm_col, cancel_col = st.columns(2)

    with confirm_col:
        if st.button(
            "Delete All",
            type="primary",
            width="stretch",
            key="confirm_bulk_delete"
        ):
            for expense_id in expense_ids:
                expense_service.delete_expense(int(expense_id))

            st.session_state.transaction_selected_ids.clear()
            st.rerun()

    with cancel_col:
        if st.button(
            "Cancel",
            width="stretch",
            key="cancel_bulk_delete"
        ):
            st.rerun()


# =========================================================
# PAGE HEADER
# =========================================================

header_col, action_col = st.columns([5, 1])

with header_col:
    st.title("Transactions")
    st.caption("View, search, and manage all your expenses.")

with action_col:
    st.write("")
    if st.button(
        "＋ Add Expense",
        type="primary",
        width="stretch"
    ):
        add_expense_dialog()


# =========================================================
# LOAD EXPENSES
# =========================================================

expenses = expense_service.get_expenses()

if expenses:
    df = pd.DataFrame(
        expenses,
        columns=[
            "ID",
            "Date",
            "Category",
            "Amount",
            "Description"
        ]
    )

    df["Date"] = pd.to_datetime(df["Date"])
    df["Amount"] = pd.to_numeric(
        df["Amount"],
        errors="coerce"
    ).fillna(0)
    df["Description"] = df["Description"].fillna("")

else:
    df = pd.DataFrame(
        columns=[
            "ID",
            "Date",
            "Category",
            "Amount",
            "Description"
        ]
    )


# =========================================================
# SUMMARY
# =========================================================

total_amount = df["Amount"].sum()
transaction_count = len(df)
average_amount = df["Amount"].mean() if not df.empty else 0
largest_amount = df["Amount"].max() if not df.empty else 0

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Spent",
        format_currency(total_amount, display_currency, "INR")
    )

with col2:
    st.metric("Transactions", f"{transaction_count:,}")

with col3:
    st.metric(
        "Average",
        format_currency(average_amount, display_currency, "INR")
    )

with col4:
    st.metric(
        "Largest Expense",
        format_currency(largest_amount, display_currency, "INR")
    )


# =========================================================
# FILTERS
# =========================================================

st.markdown(
    "<div class='section-gap'></div>",
    unsafe_allow_html=True
)

with st.container(border=True):

    st.html(
        """
        <div class="filter-title">🔎 Search & Filter</div>
        <div class="filter-subtitle">Find exactly what you're looking for.</div>
        """
    )

    search_col, category_col, sort_col = st.columns([2, 1, 1])

    with search_col:
        search = st.text_input(
            "Search",
            placeholder="Search description or category...",
            key="transaction_search"
        )

    with category_col:
        categories = ["All Categories"] + expense_service.get_categories()
        selected_category = st.selectbox(
            "Category",
            categories,
            key="transaction_category"
        )

    with sort_col:
        sort_option = st.selectbox(
            "Sort By",
            [
                "Newest First",
                "Oldest First",
                "Highest Amount",
                "Lowest Amount",
                "ID — Highest First",
                "ID — Lowest First",
                "Category A → Z",
                "Category Z → A"
            ],
            key="transaction_sort"
        )

    date_col1, date_col2 = st.columns(2)

    if not df.empty:
        min_date = df["Date"].min().date()
        max_date = df["Date"].max().date()
    else:
        min_date = pd.Timestamp.today().date()
        max_date = pd.Timestamp.today().date()

    with date_col1:
        date_from = st.date_input(
            "From Date",
            value=min_date,
            key="transaction_date_from"
        )

    with date_col2:
        date_to = st.date_input(
            "To Date",
            value=max_date,
            key="transaction_date_to"
        )

    # ---------------------------------------------------------
    # Amount filters
    # ---------------------------------------------------------
    # Amounts are stored in INR.  The inputs are displayed in
    # the user's selected currency.  Keep the widget keys
    # currency-specific so switching currency creates a fresh
    # pair of controls.
    # ---------------------------------------------------------
    amount_col1, amount_col2 = st.columns(2)

    if not df.empty:
        max_possible_amount = float(
            convert_currency(
                float(df["Amount"].max()),
                from_currency="INR",
                to_currency=display_currency
            )
        )
    else:
        max_possible_amount = 0.0

    with amount_col1:
        amount_min = st.number_input(
            f"Minimum Amount ({display_currency})",
            min_value=0.0,
            value=0.0,
            step=100.0,
            format="%.2f",
            key=f"transaction_amount_min_{display_currency}"
        )

    with amount_col2:
        amount_max_display = st.number_input(
            f"Maximum Amount ({display_currency})",
            min_value=0.0,
            value=max_possible_amount,
            step=100.0,
            format="%.2f",
            key=f"transaction_amount_max_{display_currency}"
        )

# =========================================================
# APPLY FILTERS
# =========================================================

filtered_df = df.copy()

if search.strip():
    search_text = search.strip().lower()
    filtered_df = filtered_df[
        filtered_df["Description"].str.lower().str.contains(
            search_text,
            na=False
        )
        |
        filtered_df["Category"].str.lower().str.contains(
            search_text,
            na=False
        )
    ]

if selected_category != "All Categories":
    filtered_df = filtered_df[
        filtered_df["Category"] == selected_category
    ]

filtered_df["Date"] = pd.to_datetime(
    filtered_df["Date"],
    errors="coerce"
)

if date_from <= date_to:
    filtered_df = filtered_df[
        (filtered_df["Date"].dt.date >= date_from)
        &
        (filtered_df["Date"].dt.date <= date_to)
    ]

# =========================================================
# AMOUNT FILTER — CURRENCY SAFE
# =========================================================
#
# IMPORTANT: Do NOT convert the user's max value back to INR.
# The UI value is rounded to 2 decimals, while the exchange-rate
# calculation may contain more precision. A round trip such as
# USD -> INR can therefore turn a displayed $1.05 into slightly
# less than ₹100 and incorrectly remove a ₹100 transaction.
#
# Instead, convert the stored INR transaction amounts once to the
# selected display currency and compare in that currency.
#
# Also, when the max input is still the automatically calculated
# maximum, treat it as "no maximum filter".
# =========================================================

if not filtered_df.empty:

    if display_currency == "INR":
        display_amounts = filtered_df["Amount"].astype(float)
    else:
        exchange_rate = float(
            convert_currency(
                1,
                from_currency="INR",
                to_currency=display_currency
            )
        )

        display_amounts = (
            filtered_df["Amount"].astype(float) * exchange_rate
        )

    # The input is shown to two decimal places. Use a small tolerance
    # so a value such as 1.0467 is still considered inside a displayed
    # maximum of 1.05.
    FILTER_EPSILON = 0.005

    # Minimum is a real restriction only when the user moved it above 0.
    if float(amount_min) > FILTER_EPSILON:
        filtered_df = filtered_df[
            display_amounts >= float(amount_min) - FILTER_EPSILON
        ]

    # Maximum is a real restriction only when the user lowered it
    # below the automatically calculated maximum.
    if float(amount_max_display) < float(max_possible_amount) - FILTER_EPSILON:
        filtered_df = filtered_df[
            display_amounts <= float(amount_max_display) + FILTER_EPSILON
        ]

if sort_option == "Newest First":
    filtered_df = filtered_df.sort_values("Date", ascending=False)
elif sort_option == "Oldest First":
    filtered_df = filtered_df.sort_values("Date", ascending=True)
elif sort_option == "Highest Amount":
    filtered_df = filtered_df.sort_values("Amount", ascending=False)
elif sort_option == "Lowest Amount":
    filtered_df = filtered_df.sort_values("Amount", ascending=True)
elif sort_option == "ID — Highest First":
    filtered_df = filtered_df.sort_values("ID", ascending=False)
elif sort_option == "ID — Lowest First":
    filtered_df = filtered_df.sort_values("ID", ascending=True)
elif sort_option == "Category A → Z":
    filtered_df = filtered_df.sort_values("Category", ascending=True)
elif sort_option == "Category Z → A":
    filtered_df = filtered_df.sort_values("Category", ascending=False)


# =========================================================
# RESULT COUNT / CLEAR
# =========================================================

st.markdown(
    "<div class='section-gap-small'></div>",
    unsafe_allow_html=True
)

result_col1, result_col2 = st.columns([4, 1])

with result_col1:
    st.html(
        f"""
        <div class="result-count">
            Showing <strong>{len(filtered_df)}</strong>
            transaction{"s" if len(filtered_df) != 1 else ""}
        </div>
        """
    )

with result_col2:
    if st.button(
        "Clear Filters",
        key="clear_transaction_filters"
    ):
        for key in [
            "transaction_search",
            "transaction_category",
            "transaction_sort",
            "transaction_date_from",
            "transaction_date_to",
        ]:
            st.session_state.pop(key, None)

        # Amount widgets use currency-specific keys, e.g.
        # transaction_amount_max_INR / transaction_amount_max_USD.
        # Clear every currency-specific amount widget as well.
        for key in list(st.session_state.keys()):
            if (
                key.startswith("transaction_amount_min_")
                or key.startswith("transaction_amount_max_")
            ):
                st.session_state.pop(key, None)

        st.rerun()


# =========================================================
# TRANSACTION TABLE WITH ROW ACTIONS
# =========================================================

if filtered_df.empty:

    st.html(
        """
        <div class="empty-transactions">
            <div class="empty-icon">🧾</div>
            <div class="empty-title">No transactions found</div>
            <div class="empty-text">
                Try changing your filters or add a new expense.
            </div>
        </div>
        """
    )

else:

    st.html(
        """
        <div class="transaction-table-header">
            <div class="transaction-select-header">Select</div>
            <div>ID</div>
            <div>Date</div>
            <div>Category</div>
            <div>Amount</div>
            <div>Description</div>
            <div>Actions</div>
        </div>
        """
    )

    # Keep the transaction list scrollable so the page does not become enormous.
    with st.container(height=460, border=True):

        for _, row in filtered_df.iterrows():

            expense_id = int(row["ID"])
            is_selected = expense_id in st.session_state.transaction_selected_ids

            cols = st.columns(
                [0.55, 0.55, 1.05, 1.05, 1.05, 1.8, 0.95],
                vertical_alignment="center"
            )

            with cols[0]:
                checked = st.checkbox(
                    "Select transaction",
                    value=is_selected,
                    key=f"select_transaction_{expense_id}",
                    label_visibility="collapsed"
                )

                if checked:
                    st.session_state.transaction_selected_ids.add(expense_id)
                else:
                    st.session_state.transaction_selected_ids.discard(expense_id)

            with cols[1]:
                st.write(expense_id)

            with cols[2]:
                st.write(row["Date"].strftime("%d %b %Y"))

            with cols[3]:
                st.write(row["Category"])

            with cols[4]:
                st.write(
                    format_currency(
                        row["Amount"],
                        display_currency,
                        "INR"
                    )
                )

            with cols[5]:
                description = row["Description"] or "—"
                st.write(description)

            with cols[6]:

                action_cols = st.columns(2)

                with action_cols[0]:
                    if st.button(
                        "✏️",
                        key=f"row_edit_{expense_id}",
                        help="Edit this expense"
                    ):
                        edit_expense_dialog(expense_id)

                with action_cols[1]:
                    if st.button(
                        "🗑️",
                        key=f"row_delete_{expense_id}",
                        help="Delete this expense"
                    ):
                        delete_expense_dialog(expense_id)


    # =====================================================
    # BULK ACTIONS
    # =====================================================

    selected_ids = [
        int(expense_id)
        for expense_id in st.session_state.transaction_selected_ids
        if expense_id in set(filtered_df["ID"].astype(int))
    ]

    # Remove selections that are no longer present after filtering.
    visible_ids = set(filtered_df["ID"].astype(int))
    st.session_state.transaction_selected_ids.intersection_update(
        visible_ids
    )

    if selected_ids:

        st.markdown(
            "<div class='section-gap-small'></div>",
            unsafe_allow_html=True
        )

        delete_col, info_col, spacer = st.columns([1, 2, 4])

        with delete_col:
            if st.button(
                f"🗑️ Delete Selected ({len(selected_ids)})",
                type="primary",
                width="stretch",
                key="delete_selected"
            ):
                bulk_delete_dialog(
                    selected_ids,
                    filtered_df
                )

        with info_col:
            st.html(
                f"""
                <div class="selected-count">
                    {len(selected_ids)} transaction
                    {"s" if len(selected_ids) != 1 else ""} selected
                </div>
                """
            )


# =========================================================
# PAGE STYLING
# =========================================================

st.html(
    """
    <style>

    .section-gap { height: 16px; }
    .section-gap-small { height: 8px; }

    .filter-title {
        font-size: 16px;
        font-weight: 700;
        color: #f4f5f7;
    }

    .filter-subtitle {
        font-size: 12px;
        color: #777f8f;
        margin-top: 4px;
        margin-bottom: 18px;
    }

    .result-count {
        color: #777f8f;
        font-size: 12px;
        padding: 8px 0;
    }

    .result-count strong { color: #e8eaf0; }

    .empty-transactions {
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 70px 20px;
        text-align: center;
        background: rgba(255,255,255,0.015);
        margin-top: 10px;
    }

    .empty-icon { font-size: 36px; margin-bottom: 12px; }

    .empty-title {
        font-size: 16px;
        font-weight: 700;
        color: #e8eaf0;
    }

    .empty-text {
        font-size: 12px;
        color: #6f7685;
        margin-top: 5px;
    }

    .selected-count {
        padding: 9px 12px;
        border-radius: 9px;
        background: rgba(124,58,237,0.10);
        border: 1px solid rgba(124,58,237,0.18);
        color: #a78bfa;
        font-size: 11px;
        text-align: center;
    }

    .transaction-table-header {
        display: grid;
        grid-template-columns: 0.55fr 0.55fr 1.05fr 1.05fr 1.05fr 1.8fr 0.95fr;
        gap: 0;
        align-items: center;
        padding: 10px 12px;
        margin-top: 10px;
        border: 1px solid rgba(255,255,255,0.08);
        border-bottom: none;
        border-radius: 12px 12px 0 0;
        background: rgba(255,255,255,0.035);
        color: #8e96a8;
        font-size: 11px;
        font-weight: 600;
    }

    .transaction-select-header { padding-left: 4px; }

    .dialog-icon {
        width: 46px;
        height: 46px;
        border-radius: 13px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: rgba(99,102,241,0.12);
        border: 1px solid rgba(129,140,248,0.15);
        font-size: 21px;
        margin-bottom: 12px;
    }

    .delete-icon {
        font-size: 30px;
        margin-bottom: 10px;
    }

    .dialog-title {
        font-size: 20px;
        font-weight: 750;
        margin-bottom: 5px;
    }

    .dialog-subtitle {
        color: #8e96a8;
        font-size: 12px;
        margin-bottom: 18px;
    }

    .delete-preview,
    .bulk-summary {
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 12px 14px;
        background: rgba(255,255,255,0.025);
        margin-bottom: 16px;
    }

    .delete-row,
    .bulk-summary-row {
        display: flex;
        justify-content: space-between;
        gap: 15px;
        padding: 8px 0;
        border-bottom: 1px solid rgba(255,255,255,0.05);
        font-size: 12px;
    }

    .delete-row:last-child,
    .bulk-summary-row:last-child { border-bottom: none; }

    .delete-row span,
    .bulk-summary-row span { color: #777f8f; }

    .delete-row strong,
    .bulk-summary-row strong { color: #e8eaf0; }

    </style>
    """
)
